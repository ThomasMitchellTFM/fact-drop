# Browser regression tests

Run from the repository root. The game itself needs only `index.html`. These developer checks use Python 3.12, unittest and Playwright.

## Cloud checkout

The cloud image includes Python, Playwright and Chromium.

```sh
CHROMIUM_PATH=/usr/bin/chromium python -m unittest discover -s tests -v
```

## Clean machine

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install playwright==1.56.0
python -m playwright install chromium
python -m unittest discover -s tests -v
```

On Windows, activate with `.venv\Scripts\Activate.ps1` in PowerShell. Linux hosts missing browser libraries may need `python -m playwright install --with-deps chromium`. CI uses Chrome already installed on the GitHub runner. Set `CHROMIUM_PATH` to use another installed Chromium executable.

## Coverage and conventions

- `browser.py` serves only the checkout's HTML under a project subpath on a temporary loopback port. Each test uses an isolated browser context. Unexpected requests and uncaught errors fail the test.
- `test_game.py` covers live startup, parsing, imports, the 96-case route matrix, player allocation, finish restrictions and a two-team win.
- `test_classroom.py` checks projector layouts, teacher controls, timing, repeat prevention, landing geometry, review and cached drawing. It also checks a single toolbar row and separate caption and score areas at 1100×675, pause and resume through Settings, and optional music with effects disabled.
- `test_lessons.py` covers editor diagnostics, storage failures, voice pack import, embedded lessons, recorded word timing and simulated speech events.
- `test_narrate.py` checks both branch routes, legacy dialogue, the generation budget and cache reuse. A mock replaces the paid API. CI needs no ElevenLabs credentials or audio files.

Use `-p test_game.py` after the discovery options for just one module. Prefer real buttons and keys for user actions. Controlled tests advance the game's frame callback with `step(milliseconds)` in the test browser and can force a roll or complete an utterance. They are deterministic logic checks. Keep a real-clock test for startup and check real voices on classroom hardware.

For a change, reproduce the failure in a small test before fixing it. Keep runtime assets inline so a teacher can still open a single downloaded HTML file. The source was formatted with Prettier 3.6.2 using `--print-width 100 --single-quote --html-whitespace-sensitivity ignore`. Avoid combining repository-wide formatting with logic edits.

## Shared voice cache

The regular suite runs without boto3, AWS credentials or a paid ElevenLabs account. It exercises a fake S3 bucket, session limits, origin checks and a real loopback game in Chromium with simulated provider responses. Keep `tools/voice_cache.py` and `tests/test_voice_cache.py` aligned with the [shared project](https://github.com/ThomasMitchellTFM/classroom-voice-cache).

For an authorized live check, follow the [teacher instructions](../README.md#use-the-shared-voice-cache-in-the-game) with the default zero budget. Use a fresh checkout and a bucket seeded with the short sample. Check for 44 recordings, export the pack and play the opening question. Verify that the standard static game hides the shared controls and can import the same pack.
