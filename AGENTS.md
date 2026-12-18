# Working on Fact Drop

Fact Drop is a self-contained classroom game. The markup, styles, JavaScript and embedded sample lesson live in `index.html`. See `README.md` for game rules, controls and the TSV format. The files in `datasets/` are importable examples.

## Run locally

Use the existing checkout in cloud tasks. Create a Git worktree only if explicitly requested. No package installation, build or credentials are required.

Cloud Chromium blocks local file URLs. From the repository root, run the following in a separate terminal if the server is not already running.

```sh
python -m http.server 8000 --bind 127.0.0.1
```

Open `http://127.0.0.1:8000/index.html` in Chromium. Use a fresh browser context to avoid loading a previously saved lesson.

## Verify changes

Run `CHROMIUM_PATH=/usr/bin/chromium python -m unittest discover -s tests -v` in the cloud environment. The tests start a temporary loopback server. For game changes, also verify this browser smoke test and report any uncaught JavaScript errors.

1. Confirm the game mode dialog opens. Select **Single player** with the recommended target.
2. Check that **Forces and Motion — Trophy Race Test** shows four facts and a 25 m target.
3. Click **Start**. Check for a situation question and a **Pause** control. The first question varies because the lesson is shuffled. Timed words are expected when speech is unavailable.

For scoring or turn changes, also check **Two teams** through a completed fact and verify the active team switches. For import changes, load the TSV examples through **Load / edit TSV** and check both branching and legacy rows described in the README.

Preserve offline operation when editing the game. If changing the default lesson, check both the embedded copy and `datasets/short_sample.tsv` because the game can run without the datasets directory.

## Development references

See [the audit and roadmap](docs/audit-roadmap.md) for outstanding decisions and [the browser test guide](tests/README.md) for coverage and setup. Update the roadmap when resolving a finding or changing the plan.
