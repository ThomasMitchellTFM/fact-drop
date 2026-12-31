"""Shared private narration cache v1. Keep in sync in Fact Drop and Knowledge Run."""

import base64
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
import urllib.error
import urllib.request
import uuid

MODEL = "eleven_multilingual_v2"
AUDIO_FORMAT = "mp3_44100_128"
LEASE_SECONDS = 300
MAX_BYTES = 32 * 1024 * 1024


def object_key(voice, text):
    # v1 fixes the endpoint, default voice settings and word alignment algorithm.
    identity = json.dumps([MODEL, AUDIO_FORMAT, voice, text]).encode()
    return "v1/" + hashlib.sha256(identity).hexdigest() + ".json"


def local_path(folder, voice, text):
    # Preserve Fact Drop's existing timed recordings.
    identity = json.dumps([MODEL, voice, text]).encode()
    return folder / (hashlib.sha256(identity).hexdigest() + ".json")


def validate(clip, text):
    if not isinstance(clip, dict) or set(clip) != {"audio", "starts"}:
        raise ValueError("Invalid timed recording.")
    starts = clip["starts"]
    if (not isinstance(starts, list) or len(starts) != len(text.split())
            or not all(type(t) in (int, float) and 0 <= t < 86400 for t in starts)
            or starts != sorted(starts)):
        raise ValueError("Invalid word timings.")
    if not isinstance(clip["audio"], str):
        raise ValueError("Missing audio.")
    audio = base64.b64decode(clip["audio"], validate=True)
    if not (audio.startswith(b"ID3") or len(audio) >= 2 and audio[0] == 255 and audio[1] >= 224):
        raise ValueError("Expected MP3 audio.")
    return clip


def save(path, data):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    stream = NamedTemporaryFile(dir=path.parent, delete=False)
    tmp = Path(stream.name)
    try:
        with stream:
            stream.write(data)
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def record(voice, text, key):
    if not key:
        raise ValueError("Missing ELEVENLABS_API_KEY")
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", voice):
        raise ValueError("Invalid voice ID")
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format={AUDIO_FORMAT}",
        data=json.dumps(dict(text=text, model_id=MODEL)).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=60) as response:
            result = json.load(response)
    except urllib.error.HTTPError as error:
        raise ValueError(f"ElevenLabs returned HTTP {error.code}. Check key, credits and voice.") from None
    if not isinstance(result, dict) or not isinstance(result.get("alignment"), dict):
        raise ValueError("Missing ElevenLabs alignment.")
    alignment = result["alignment"]
    if not alignment or "".join(alignment["characters"]) != text:
        raise ValueError("Unexpected alignment text")
    times = alignment["character_start_times_seconds"]
    if len(times) != len(text):
        raise ValueError("Incomplete alignment")
    return validate(dict(audio=result["audio_base64"],
                         starts=[times[m.start()] for m in re.finditer(r"\S+", text)]), text)


def connect(bucket):
    try:
        import boto3
        from botocore.config import Config
        from botocore.exceptions import BotoCoreError, ClientError
    except ImportError:
        raise ValueError('S3 mode requires python -m pip install "boto3>=1.36,<2"') from None
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,61}[a-z0-9]", bucket):
        raise ValueError("Use the bucket name alone, without s3:// or a path.")
    try:
        client = boto3.client("s3", config=Config(
            connect_timeout=5, read_timeout=20, retries={"total_max_attempts": 3},
            ignore_configured_endpoint_urls=True))
    except (BotoCoreError, ClientError) as error:
        raise ValueError(f"AWS client setup failed ({type(error).__name__}).") from None
    return Cache(client, bucket, (BotoCoreError, ClientError))


class Cache:
    def __init__(self, client, bucket, aws_errors):
        self.client = client
        self.bucket = bucket
        self.aws_errors = aws_errors

    record = staticmethod(record)

    @staticmethod
    def export_mp3(folder, voice, text, target):
        clip = validate(json.loads(local_path(folder, voice, text).read_bytes()), text)
        save(target, base64.b64decode(clip["audio"]))

    def _request(self, method, name, **options):
        try:
            result = getattr(self.client, method)(Bucket=self.bucket, Key=name, **options)
            if "Body" in result:
                body = result["Body"]
                try:
                    result["Body"] = body.read(MAX_BYTES + 1)
                finally:
                    body.close()
            return result
        except self.aws_errors as error:
            code = getattr(error, "response", {}).get("Error", {}).get("Code", type(error).__name__)
            if method == "get_object" and code == "NoSuchKey":
                return None
            if method == "head_object" and code in ("404", "NoSuchKey"):
                return None
            if code in ("PreconditionFailed", "ConditionalRequestConflict"):
                raise ValueError("Another writer claimed this clip. Retry the build.") from None
            raise ValueError(f"S3 {method} failed ({code}). Check bucket, region and access.") from None

    def _put(self, name, value, etag=None):
        condition = {"IfMatch": etag} if etag else {"IfNoneMatch": "*"}
        data = json.dumps(value, allow_nan=False).encode()
        if len(data) > MAX_BYTES:
            raise ValueError("Recording exceeds the shared cache size limit.")
        mime = "application/vnd.voice-cache.lease+json" if "recording" in value else "application/json"
        return self._request("put_object", name, Body=data, ContentType=mime,
                             ServerSideEncryption="AES256", **condition)["ETag"]

    def resolve(self, folder, voice, text, *, dry=False, generate=None):
        """Read or seed one clip. Only an explicitly supplied callback can incur TTS charges."""
        name = object_key(voice, text)
        path = local_path(folder, voice, text)
        local = validate(json.loads(path.read_bytes()), text) if path.exists() else None
        if local and dry:
            return local
        # With a local copy, avoid transferring a second MP3 on each build.
        if local:
            head = self._request("head_object", name)
            if not head:
                self._put(name, local)
                return local
            if head["ContentType"] == "application/json":
                return local
        result = self._request("get_object", name)
        etag = None
        if result:
            if len(result["Body"]) > MAX_BYTES:
                raise ValueError("Oversized S3 recording.")
            value = json.loads(result["Body"])
            if isinstance(value, dict) and set(value) == {"recording"}:
                age = (datetime.now(timezone.utc) - result["LastModified"]).total_seconds()
                if age < LEASE_SECONDS:
                    raise ValueError("Recording in progress. Retry in up to five minutes.")
                etag = result["ETag"]
            else:
                clip = validate(value, text)
                if not dry and not local:
                    save(path, result["Body"])
                return local or clip
        if local:
            self._put(name, local, etag)
            return local
        if dry or generate is None:
            return None
        # Reserve before spending credits. Only this writer can replace its unique marker.
        claim = self._put(name, {"recording": uuid.uuid4().hex}, etag)
        clip = validate(generate(), text)
        save(path, json.dumps(clip).encode())
        self._put(name, clip, claim)
        return clip

    def missing(self, folder, requests, dry):
        """Bound parallel S3 reads. Leave paid work sequential and outside the pool."""
        def available(pair):
            return self.resolve(folder, *pair, dry=dry) is not None

        with ThreadPoolExecutor(max_workers=6) as pool:
            return [pair for pair, hit in zip(requests, pool.map(available, requests)) if not hit]
