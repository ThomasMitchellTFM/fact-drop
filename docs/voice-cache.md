# Shared ElevenLabs voice cache

Use one private Amazon S3 bucket to prepare recordings for **Fact Drop** and **Knowledge Run** on multiple computers. Only the Python tools need network access. A finished lesson still works offline. No AWS or ElevenLabs credentials go into either game, the bucket objects or a voice pack.

## Set up a teacher computer

Use the updated checkout for the game you are preparing. Keep `tools/voice_cache.py` next to its helper. Run commands from that game's repository root. Examples use Bash and Python 3.10 or later.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install 'boto3>=1.36,<2'
export AWS_DEFAULT_REGION=ap-southeast-1
export VOICE_BUCKET='REPLACE-WITH-YOUR-PRIVATE-BUCKET-NAME'
```

Use the bucket's actual region. On Windows use `.venv\Scripts\Activate.ps1` and PowerShell's `$env:VOICE_BUCKET` and `$env:AWS_DEFAULT_REGION`. On any platform, supply the bare bucket name to `--s3-bucket`. **Omit this option for local-only operation.** Setting the variable by itself does not enable sharing.

Use a trusted AWS role or a signed-in AWS profile with the permissions below. Boto3 also accepts the standard AWS credential environment variables, including `AWS_SESSION_TOKEN` for temporary credentials. Use a secret manager for `ELEVENLABS_API_KEY`. Cache-only command-line builds need only AWS access. The Knowledge Run server also needs ElevenLabs **Voices read** to list voices. Generating speech requires **Text to speech** access and available credits.

### Fact Drop

**From the game** — Run `python tools/voice_server.py` with `VOICE_BUCKET` set. Open [the teacher game](http://127.0.0.1:8766/) and choose **Settings → Voices → Sync recordings**. See the [teacher instructions](../README.md#use-the-shared-voice-cache-in-the-game) for offline export and the optional session budget. The server accepts lessons up to 512 KiB per JSON request, 1,000 unique recording requests and 10,000 characters per line. Syncing a different lesson or tab replaces the pending generation list. The character limit covers all tabs until the server restarts. Attempted provider calls count even if the response is lost.

**From a TSV file** — Use these commands to prepare a standalone game and matching pack.

```bash
python tools/narrate.py datasets/short_sample.tsv --s3-bucket "$VOICE_BUCKET"
python tools/narrate.py datasets/short_sample.tsv --s3-bucket "$VOICE_BUCKET" --generate 0
```

1. The first command counts characters still needing speech. It can read S3 and writes nothing.
2. The second synchronizes existing timed clips and builds from cache. **Zero prevents paid generation.** It fails if any line is missing. A successful build replaces the same-named files in `narration/`. Back up any earlier versions first.
3. For new audio, replace zero with the maximum number of missing characters you approve. If the estimate exceeds this limit, no text goes to ElevenLabs. Both routes count. Alice and George are the defaults. Use `--voice1 ID --voice2 ID` to change voices.
4. Open the generated HTML, or load the TSV and import its `.voices.json` through **Settings → Voices → Load ElevenLabs pack**.

The helper checks eligible recordings in `narration/cache/`, including recordings made before S3 support. On a build it uploads local clips missing from S3, checks existing objects by HEAD and downloads missing local clips. The budget controls ElevenLabs calls. S3 synchronization can occur before an over-budget exit.

### Knowledge Run

**From a script** — In **Questions & settings**, turn on question or answer narration, choose a reading style and export a voice script. Substitute the script path and voice ID as needed. This example uses George.

```bash
python tools/elevenlabs_pack.py lesson.kr-script.json --voice-id JBFqnCBsd6RMkjVDRZzb --s3-bucket "$VOICE_BUCKET" --dry-run
python tools/elevenlabs_pack.py lesson.kr-script.json --voice-id JBFqnCBsd6RMkjVDRZzb --s3-bucket "$VOICE_BUCKET"
```

The estimate reads the caches. The second command downloads hits and asks for confirmation before synthesizing missing lines. Answer **N** to avoid spending credits. Open the resulting `.kr-voice.json` through **Open voice pack**, then **Apply changes**. Rename an earlier pack before rebuilding.

**From the game** — Run the following on the teacher computer.

```bash
python tools/elevenlabs_game.py --s3-bucket "$VOICE_BUCKET"
```

Open [the local game](http://127.0.0.1:8765/), load account voices, select a voice and choose **Prepare narration**. The dialog shows the full script size. Only uncached lines use credits. Use the script dry run for a cache-aware estimate. Save the pack before closing. Stop the server with Ctrl+C. Keep it bound to loopback. Public GitHub Pages cannot access the server's secrets.

Knowledge Run checks `.kr-clips/` beside the script or in the server's project root. Existing MP3s are used locally. They have no word timings and cannot seed Fact Drop. In S3 mode new recordings include timings, and Knowledge Run extracts the MP3 for playback. A local-only Knowledge Run recording will remain local.

## How sharing works

1. The helper determines the exact spoken line. Fact Drop pronounces underscores as “blank”. Knowledge Run may add a phrase for the selected reading style.
2. A shared hit requires the same **voice ID, model, output format and exact spoken text**. Case, punctuation and whitespace matter. App name, TSV filename, speaker number and question order do not. A change to one line leaves other matches reusable.
3. On an approved miss the helper reserves that key, calls ElevenLabs over HTTPS once, saves the result locally and publishes it to S3. Other builds can use the same audio without a new generation request. S3 stores data. The Python helper runs the integration. No Lambda, web API, public bucket or CORS rule is needed.
4. Play, replay and shuffle use the finished pack. S3 storage, requests and any applicable data transfer are billed by AWS. ElevenLabs charges depend on plan and model. A character limit is not a currency limit.

### Storage contract for developers

| Field | v1 contract |
| --- | --- |
| Object key | `v1/<sha256>.json`, lowercase hex of Python `json.dumps([MODEL, AUDIO_FORMAT, voice_id, spoken_text]).encode("utf-8")` with default separators and ASCII escaping |
| Provider | `POST /v1/text-to-speech/{voice_id}/with-timestamps?output_format=mp3_44100_128`, model `eleven_multilingual_v2`, default voice settings |
| Ready object | JSON with only `audio` (base64 MP3) and `starts` (ordered nonnegative seconds, one per whitespace-separated word). Maximum object size 32 MiB. |
| Temporary claim | JSON with a random `recording` token. Conditional PUT with `If-None-Match: *` creates it. The writer publishes with `If-Match` on its ETag. A stale claim can be replaced conditionally after five minutes. |
| Data protection | HTTPS via AWS SDK, SSE-S3 (AES256), no public reads. Keys contain a digest. Anyone with read access can still hear the lesson. |

Each checkout carries the same `tools/voice_cache.py` and `tests/test_voice_cache.py`. Keep both copies in sync. Change the namespace **and** local cache identity before changing defaults, voice settings or timing semantics. Integrations should use `object_key()` instead of reimplementing serialization. Tests use a fake S3 service and mocked speech responses.

### Access and retention

Use a dedicated private bucket with all four S3 Block Public Access settings on, ACLs disabled and SSE-S3. A same-account role for trusted generators can use this example identity policy. Replace both occurrences of `BUCKET`. Keep read and write access limited to authorized staff. A writer can affect playback on every machine.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow", "Action": "s3:ListBucket", "Resource": "arn:aws:s3:::BUCKET"},
    {"Effect": "Allow", "Action": ["s3:GetObject", "s3:PutObject"], "Resource": "arn:aws:s3:::BUCKET/v1/*"}
  ]
}
```

ListBucket lets S3 distinguish missing objects from access denials. The helpers do not need delete, ACL, IAM or bucket administration access. Use a separate operator role for maintenance. Do not grant browser users AWS access. Only use material and voices you may share with the provider and authorized bucket users. Keep student identifiers out of lessons. Protect local clips, scripts, packs and standalone HTML, which may include the full bank.

The helper never deletes recordings or sets a lifecycle policy. Keep reusable clips until deliberately retired. Expiration can cause new charges. To remove a recording, stop builds, identify its key with the code below, and have an authorized operator remove it and any historical versions if applicable. Remove corresponding local cache files and exported copies on all machines, or they can restore the object or keep playing it. For a full shutdown, omit the flag, revoke generator access and assess backups before emptying or deleting the bucket.

```bash
python -c 'from tools.voice_cache import object_key; print(object_key(input("Voice ID: "), input("Spoken line: ")))'
```

### Troubleshooting

| Symptom | Action |
| --- | --- |
| AccessDenied, missing credentials, timeout or wrong region | Check the active profile, region, bucket and permissions. The helper stops on AWS errors to avoid accidental paid requests. For offline use, omit the S3 option and keep the budget at zero or decline generation. |
| Recording in progress or competing writer | Retry once the first build finishes. After a crash, wait five minutes and retry on the original machine so its local copy can repair a failed upload. |
| Invalid audio, JSON or timing data | Stop generation. Inspect the object and the local copy separately. Restore a trusted copy before retrying. No automatic paid repair occurs. |
| ElevenLabs error or lost connection | Check the account, voice permissions and usage history before retrying. A provider may bill a request even if the response is lost. The lease reduces duplicate work but does not guarantee exactly-once billing. |
| Different voices or unexpected misses | Confirm the exact voice ID and final spoken line. Check the reading style and whether the older local clip has timings. |
