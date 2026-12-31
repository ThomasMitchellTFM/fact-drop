"""Contract tests for both apps. No AWS credentials, network or paid calls."""

import base64
from datetime import datetime, timedelta, timezone
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from tools import voice_cache as vc


class ServiceError(Exception):
    def __init__(self, code):
        self.response = {"Error": {"Code": code}}


class S3:
    def __init__(self):
        self.items = {}
        self.writes = 0

    def get_object(self, Bucket, Key):
        if Key not in self.items:
            raise ServiceError("NoSuchKey")
        item = self.items[Key]
        return dict(item, Body=io.BytesIO(item["Body"]))

    def head_object(self, Bucket, Key):
        if Key not in self.items:
            raise ServiceError("404")
        return {"ContentType": self.items[Key]["ContentType"]}

    def put_object(self, Bucket, Key, Body, ContentType, ServerSideEncryption,
                   IfMatch=None, IfNoneMatch=None):
        assert ServerSideEncryption == "AES256"
        if Key in self.items:
            if IfMatch != self.items[Key]["ETag"]:
                raise ServiceError("PreconditionFailed")
        else:
            assert IfNoneMatch == "*"
        self.writes += 1
        self.items[Key] = dict(ETag=str(self.writes), Body=Body, ContentType=ContentType,
                               LastModified=datetime.now(timezone.utc))
        return {"ETag": str(self.writes)}


class SharedTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.s3 = S3()
        self.cache = vc.Cache(self.s3, "test", (ServiceError,))
        self.pair = ("voice", "Hello world")
        self.clip = dict(audio=base64.b64encode(b"ID3-test").decode(), starts=[0, 0.35])
        self.generate = Mock(return_value=self.clip)
        self.name = vc.object_key(*self.pair)

    def test_claim_generate_reuse_without_text_or_credentials(self):
        self.assertIsNone(self.cache.resolve(self.folder, *self.pair, dry=True, generate=self.generate))
        self.assertFalse(self.s3.items)
        self.cache.resolve(self.folder, *self.pair, generate=self.generate)
        self.assertEqual(self.s3.writes, 2)
        self.assertEqual(json.loads(self.s3.items[self.name]["Body"]), self.clip)
        self.assertNotIn("Hello", self.name)
        other = self.folder / "cold"
        self.assertFalse(self.cache.missing(other, [self.pair], dry=True))
        self.assertFalse(other.exists())
        self.assertEqual(self.cache.resolve(other, *self.pair, generate=self.generate), self.clip)
        self.generate.assert_called_once_with()
        self.assertNotEqual(self.name, vc.object_key("other", self.pair[1]))
        self.assertNotEqual(self.name, vc.object_key(self.pair[0], "Hello world!"))

    def test_seed_local_only_once(self):
        vc.save(vc.local_path(self.folder, *self.pair), json.dumps(self.clip).encode())
        for dry in [True, False, False]:
            self.assertFalse(self.cache.missing(self.folder, [self.pair], dry=dry))
            self.assertEqual(self.s3.writes, int(not dry))

    def test_failed_publish_preserves_paid_clip_and_allows_repair(self):
        original = self.s3.put_object

        def fail_publish(**kwargs):
            if "IfMatch" in kwargs:
                raise ServiceError("AccessDenied")
            return original(**kwargs)

        with patch.object(self.s3, "put_object", fail_publish):
            with self.assertRaisesRegex(ValueError, "AccessDenied"):
                self.cache.resolve(self.folder, *self.pair, generate=self.generate)
        with self.assertRaisesRegex(ValueError, "in progress"):
            self.cache.resolve(self.folder / "other", *self.pair, generate=self.generate)
        self.s3.items[self.name]["LastModified"] -= timedelta(minutes=6)
        self.cache.resolve(self.folder, *self.pair, generate=self.generate)
        self.generate.assert_called_once_with()
        self.assertEqual(json.loads(self.s3.items[self.name]["Body"]), self.clip)

    def test_conflicts_and_denied_reads_never_generate(self):
        with patch.object(self.s3, "put_object", side_effect=ServiceError("PreconditionFailed")):
            with self.assertRaisesRegex(ValueError, "Another writer"):
                self.cache.resolve(self.folder, *self.pair, generate=self.generate)
        for code in ("AccessDenied", "NoSuchBucket", "SlowDown"):
            with patch.object(self.s3, "get_object", side_effect=ServiceError(code)):
                with self.assertRaisesRegex(ValueError, code):
                    self.cache.resolve(self.folder, *self.pair, generate=self.generate)
        self.generate.assert_not_called()

    def test_bad_recordings_never_trigger_paid_retries(self):
        for bad in [dict(self.clip, starts=[1, 0]), dict(self.clip, audio="AAAA"), {}]:
            self.s3.items[self.name] = {"Body": json.dumps(bad).encode()}
            with self.assertRaises(ValueError):
                self.cache.resolve(self.folder, *self.pair, generate=self.generate)
        self.generate.assert_not_called()

    def test_timed_provider_response(self):
        response = dict(audio_base64=self.clip["audio"], alignment=dict(
            characters=list("Hello world"), character_start_times_seconds=[0] * 6 + [0.35] * 5))
        with patch.object(vc.urllib.request, "build_opener") as opener:
            opener.return_value.open.return_value = io.BytesIO(json.dumps(response).encode())
            self.assertEqual(vc.record(*self.pair, "fake"), self.clip)
            request = opener.return_value.open.call_args.args[0]
            self.assertIn("/voice/with-timestamps?output_format=mp3_44100_128", request.full_url)
            self.assertEqual(json.loads(request.data), {"model_id": vc.MODEL, "text": self.pair[1]})
