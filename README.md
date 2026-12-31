# Fact Drop v6.1 — Trophy Race

A self-contained classroom activity for evaluating competing claims, testing predictions, correcting misconceptions and consolidating essential facts. The car follows a procedurally rendered stunt course. Two narrators present claims, and the class chooses which one to investigate. Both routes lead to the same verified fact, but the roadways remain separate: the weaker path ends, and the car respawns on the preferred road after the evidence is explained.

[Audit and development roadmap](docs/audit-roadmap.md) · [Running the regression tests](tests/README.md) · [Release history](docs/history.md)

## Run the game

Open `index.html` in a modern desktop browser (Chrome or Edge recommended). No installation, web server, JavaScript library, API key or account is needed. For offline speech, choose locally installed voices. The embedded four-fact **Forces and Motion — Trophy Race Test** matches [short_sample.tsv](datasets/short_sample.tsv). [sample.tsv](datasets/sample.tsv) is a separate 33-fact lesson on substances and conductors. Select **Load / edit TSV → Sample lesson** to restore it if an older lesson is saved.

For GitHub Pages, place `index.html` in the root of the repository's publishing branch. Commit and push; an existing Pages deployment will update automatically. Only `index.html` is needed to play. No tests or build tools run on the classroom computer.

## Game modes

At launch, choose **Single player** or **Two teams**. Each player can select a different car/road color scheme (blue/green, orange/violet, red/gold or teal/blue). **Game mode** opens the same menu during a session. Selecting a mode starts a new run and clears previous scores and rankings. Cancel keeps the current run.

In two-team mode, the starting player is randomly selected. Teams alternate after each complete fact, including its investigation, optional elevation challenge, review and ranking animation. They receive different questions within each round. Both elevation totals and the verified ranking stay visible. Cars retain independent road systems and a 2.35-second aerial camera sweep connects their locations (skipped if car motion is off). Both teams use the same teacher-controlled screen and keyboard.

### Finish line

Choose **Recommended target**, **Custom elevation** (5–10,000 m in multiples of 5), or **One pass (no target)** in the game mode menu. The recommended target is 6 m times the number of branching opportunities per player, rounded to the nearest 5 m (minimum 5 m). This uses the best ordinary expected gain per supported claim, not a prediction of the exact length of the race. For four branching facts, the recommendation is 10 m in multiplayer and 25 m in single-player. The right-hand scorebug shows the finish target.

In a race, the first player to reach the target on a successful jump wins. The trophy is placed on the lowest road sufficient to reach the target; all higher roads and their controls are disabled. Lower roads remain available. Misses do not win or subtract elevation. The winning fact still receives its term review and joins the ranking before the result is shown; the other team does not receive a response turn. If the first pass ends without a winner, a new shuffled round begins with the same included facts and cumulative scores. Previously revealed ranks remain visible; repeats review the same rank. A race may finish before all included facts have been reviewed. One-pass mode retains the old final-score contest, with a draw if scores are equal.

**For equal turns, choose One pass.** A target race can finish on the opening turn. The recommended 10 m two-team target in the four-fact sample can be reached with one successful mid jump. On a repeat round the first question differs from the previous final question whenever there is an alternative.

### Balanced datasets

For two teams, branching and conventional facts are separately shuffled and paired. If either group has an odd count, one random fact from that group is omitted for the entire run; this may omit two rows in a mixed dataset with both counts odd. The ranking shows only retained facts, in their original relative order. Each full round offers equal numbers of scored and review-only turns to both teams, though question difficulty and luck can differ. Two-team mode requires at least two facts of the same type; otherwise choose single player. If a newly loaded dataset cannot support two teams, the mode returns to single player. With no retained branching facts, a target race is unavailable and the session is a one-pass review. Choose an even number of similarly challenging branching facts for the cleanest competition. Restart clears the scores, selects a new starting player and randomly chooses any omissions again.

## A round

1. Narrator introduces a situation. After the narration finishes, the scenario stays visible while the class considers its own explanations (10 seconds by default, adjustable via **Before claims**). Neither claim is shown or spoken during this period. Then each narrator states a competing claim.
2. Both claims appear together. The car approaches a fork, slowing and holding at the junction if necessary. Vote as a class and click a card or press **1** for left / **2** for right. Claim placement is shuffled separately for each concept.
3. The car follows the selected route. The narrator presents a thought experiment or evidence test, then the class gets prediction time.
4. The predicted/observed outcome is explained. A shared conclusion states the reliable science, regardless of the selected path.
5. After the outcome and shared conclusion have finished narrating, a supported claim unlocks up to four elevated landing roads. Near the finish, the trophy marks the safest winning road and higher roads are unavailable. Choose a route with keys 1–4 or click its card. The chosen road has its own one-time miss probability. Successful landings add elevation; missed landings fall and respawn with no gain. Weaker claims skip the elevation challenge and run out of road. Either claim qualifies when the author marks `both`. WASTED remains visible for 3.5 seconds by default (adjustable).
6. The definition appears, then the term is revealed after the existing guessing delay. Optional alternating dialogue follows, and the term floats into its fixed rank. Only verified lesson facts enter the ranking.

Both roads are deliberately neutral until the explanation is complete: no red/green answer cues or premature failure animation. Elevation gained is the public game score, independent of scientific correctness. There is no loss of previously gained elevation or verified facts, and no immediate repeated question after a fall when multiple facts are available. The outcome and conclusion still explicitly correct the misconception. The car has ordinary scripted stunt obstacles outside fork segments; those are not correctness signals. The game never invents evidence or changes the science based on the selected path.

## TSV format

The first line contains only the lesson title. Each subsequent line is a fact, in its desired ranking order. Separate fields with **literal tabs**, not spaces or the text `\t`. Do not add a header row. Keep each fact on one physical line (no literal line breaks or tabs inside fields). Blank lines are ignored. 1–40 facts per lesson.

### Branching row (12 required fields)

| Column | Field | Purpose |
|---:|---|---|
| 1 | Term | Verified term, revealed at the end |
| 2 | Definition | Accurate definition |
| 3 | `@branch` | Literal marker enabling an investigation |
| 4 | Scenario | The situation or problem |
| 5 | Claim 1 | Narrator 1's candidate explanation |
| 6 | Claim 2 | Narrator 2's candidate explanation |
| 7 | Preferred | `1`, `2`, or `both` (determines the continuing route after the evidence; recorded in teacher log) |
| 8 | Test 1 | Thought experiment/question for claim 1 |
| 9 | Outcome 1 | Explanation of the result for claim 1 |
| 10 | Test 2 | Thought experiment/question for claim 2; `=` reuses Test 1 |
| 11 | Outcome 2 | Explanation of the result for claim 2; `=` reuses Outcome 1 |
| 12 | Shared conclusion | Verified takeaway, independent of the route |
| 13+ | Optional dialogue | Alternating narrator 1, narrator 2, narrator 1, narrator 2… after the term reveal |

Narrator numbers refer to authorship, not road positions. The two claims randomly swap left/right positions each round. Preferred can be `both` if both claims are defensible; the conclusion should explain any assumptions or trade-offs. Either narrator can be the stronger one. Use `=` only in Test 2 or Outcome 2 when the first route's text is also appropriate for the second route.

Example (actual tabs):

```tsv
Moon Mission
Mass	The amount of matter in an object, measured in kilograms.	@branch	A supply crate arrives on the Moon. Which idea should we investigate?	The crate loses mass because it weighs less.	Its mass stays the same if nothing enters or leaves.	2	Imagine sealing ten kilograms of supplies inside the crate. Nothing enters or leaves. Where would the missing matter have gone?	There is no missing matter. Weaker lunar gravity changes weight, not mass.	Imagine comparing the crate against standard masses using an ideal balance on the Moon. What changes?	The crate still balances against the same standard masses, even though the gravitational forces are smaller.	Mass stays the same when location changes without a change in the object's contents.
```

### Older rows remain valid

```tsv
Forces
Force	A push or pull.
Mass	The amount of matter in an object.	Would my mass change on the Moon?	No, your weight would change instead.
```

Rows without `@branch` in column 3 use the original v3 flow. Mix branching and conventional rows freely, e.g. three major misconceptions and five simpler vocabulary items. Blank dialogue cells preserve speaker position but are skipped. The editor previews branching and review counts, two-team eligibility and possible authoring mistakes. **Insert tab** adds a literal separator at the selection. Check warnings before loading. A misspelled branch marker still counts as legacy dialogue.

The game tries to save the loaded lesson in this browser. If storage fails, a warning appears. Keep a separate copy using **Export TSV**. To reset the lesson, select **Sample lesson** to replace the editor text, then **Load lesson** to apply it.

## Keep dataset size manageable

The route choice is local to each fact, not a permanent story state. The car continues on the preferred physical roadway, rather than merging both roads, but the next concept is independent of previous decisions. With 10 branching facts there are 20 local routes, not 1,024 authored story paths. A single shared experiment can be reused with `=`. Do not write different endings for combinations of earlier choices. If you want a narrative, make every concept a stage in a common mission and write conclusions that make sense from either route. Vary which speaker is more accurate. A partially correct claim may need an additional condition or a more complete explanation rather than a simple negation.

For a thought experiment, use a concrete scenario, a counterfactual or a prediction, then a clear scientific outcome. Separate the question from the explanation so the students can predict before seeing the answer. Avoid making the shared conclusion depend on which claim was picked. Use concise sentences to keep narration and captions readable.

## Elevation choices

| Road | Award | Miss chance | Average gain per attempt |
|---|---:|---:|---:|
| Low | 5 m | 20% | 4 m |
| Mid | 10 m | 40% | 6 m |
| High | 15 m | 60% | 6 m |
| Max | 20 m | 80% | 4 m |

Each road rolls once. Ordinary descents do not reduce your score. The teacher log distinguishes a weaker hypothesis from an unlucky miss. With car speed Off, the same scoring applies without the driving sequence.

## Controls

The teacher toolbar keeps playback and lesson actions in view. **Settings** pauses the class activity. **Done** or Escape returns to the same point, leaving the game paused if it was already paused.

- **Playback** groups the reading and thinking timers, term animation, WASTED time, car speed and graphics.
- **Voices** controls the announcer, reading speed, recordings and browser voices.
- **Sound** controls background music, effects, the engine and the WASTED overlay. The original music loop is off by default. Turn it on under **Settings → Sound → Background music**. It plays offline, softens during narration and pauses with the game. Music has its own volume and works with effects turned off.

| Control | Function |
|---|---|
| Space | Start / pause / resume |
| 1 / 2 | Pick left / right at a fork |
| 1 / 2 / 3 / 4 | Pick an elevation road when the challenge appears |
| Right arrow | Advance one stage (cannot bypass choosing a route, ongoing outcome/conclusion narration, or jump/fall resolution) |
| F | Toggle fullscreen |
| H | Hide/show the controls |
| Restart | Clear shared ranks, both elevation totals, teacher log and reshuffle |
| Game mode | Choose single player or two teams and colors. Applying starts a new run. |
| WASTED time | 2, 3.5 (default), 5, or 7 seconds of visible loss overlay |
| Before claims | 10 seconds by default after the scenario narration; 5/15/20/30 seconds, Manual (teacher advances), or Off (original behavior). Separate from the post-test prediction time. |
| Think time | 8 seconds by default after the test is read; 4/12/20 seconds or Manual (teacher advances) |
| Read time / Answer delay | Original definition reading and guessing settings |
| Float time | Time for term to move to its rank. Off skips the flight. |
| Graphics | High, Medium and Low cap canvas pixel density at 2×, 1.5× and 1×. Try Low on high-resolution laptops. Text remains sharp. |
| Replay line | Repeat the current narration or timed words and resume playback without changing the selected route. |
| Announcer / Reading speed | Narration and word timing |
| Car speed | Off / Slow / Normal / Fast (Off skips the route animation) |
| Voices | Select and preview narrator voices. Local voices only uses timed captions if the device lacks a matching local voice. A missing saved voice also uses captions until you choose a replacement or Auto. |
| Teacher log | In-session record of round, player, selected narrator, author preference and driving result. Stop projecting before opening. |
| Load / edit TSV | Paste, import, edit or export TSV |

Click a revealed term to review its definition. Click Next or Play to return to the active stage. The log and elevation total are cleared when restarting or loading a lesson. It is not a grade, and it is not persisted across reloads.

## Limitations

- Scripted 3D-style canvas animation, not a physics simulation; both paths look equally viable until the shared conclusion; the weaker path then terminates, followed by a scripted fall and respawn. Thought experiments are narrated, not separately animated simulations.
- Browser speech synthesis depends on voices installed/available on the device. Online voices may send the text to the browser's speech provider. Local voices or timed silent captions work without an online AI service. Exact word synchronization depends on speech boundary events.
- This version is designed for teacher-controlled whole-class use, not simultaneous student devices. No student accounts, network multiplayer, or adaptive AI are included. Two-team mode is local, alternating and teacher-controlled.
- Long captions scroll. Short statements and experiments work best on a classroom display.

## Optional ElevenLabs narration

Open a generated standalone HTML file to play the bundled lesson with recordings. In the standard game, load the matching TSV and choose **Settings → Voices → Load ElevenLabs pack** to import a local `.voices.json` for this session. Announcer must be On. Exact narrator and text matches use recordings and synchronized words. Other lines use browser speech or timed words. Enable **Local voices only** for offline fallback.

### Use the shared voice cache in the game

The optional teacher server connects Fact Drop to the same private S3 cache as Knowledge Run. It runs only on the teacher computer. The game continues to work on its own without Python, AWS or ElevenLabs access.

1. Follow the [AWS setup guide](docs/voice-cache.md) to install boto3, sign in to AWS and set `VOICE_BUCKET` and `AWS_DEFAULT_REGION`.
2. From the Fact Drop checkout, run `python tools/voice_server.py`. No ElevenLabs key is needed for cached audio.
3. Open [Fact Drop on this computer](http://127.0.0.1:8766/), choose a game mode and load your lesson. Select **Settings → Voices → Sync recordings**. This uploads matching local clips missing from S3 and downloads available recordings for both routes. Only sync lessons you may share with the bucket's authorized users.
4. Turn **Announcer** on and choose **Done** to play. Missing lines use browser speech or timed captions. Use **Save voice pack** to keep the recordings for offline use with the same TSV. Stop the server with Ctrl+C.

To enable **Generate missing**, set `ELEVENLABS_API_KEY` privately and restart with `python tools/voice_server.py --max-characters 500`, replacing 500 with your approved session limit. Sync first. When all missing text fits the remaining budget, the game offers generation and shows the character count before confirmation. Closing Settings stops further requests after the current line. Sync again to recover completed recordings. Defaults are Alice and George. For custom voices pass `--voice1 ID --voice2 ID` when starting the server.

The S3 controls appear only on the local server. GitHub Pages and standalone files use saved packs. The [shared cache project](https://github.com/ThomasMitchellTFM/classroom-voice-cache) maintains the implementation included in this checkout.

### Voice pack format

A `.voices.json` file holds a nonempty array of recordings. The TSV format is unchanged. To match a line, use the narrator number and exact spoken text, including punctuation, with runs of underscores pronounced as “blank”. Each pair must be unique. The game keeps the previous recordings if an import fails validation. If a clip cannot play, that line falls back to the browser or timed words.

| Field | Value |
|---|---|
| `speaker` | Narrator number, either `1` or `2` |
| `text` | Spoken line |
| `starts` | Nonnegative start times in seconds, in order, one per whitespace-separated word |
| `audio` | Base64-encoded MP3 without a data URL prefix |

### Generate recordings

Run the private generator with Python 3.10+ from the repository root. Set `ELEVENLABS_API_KEY` through your secret manager. Keep the key out of the HTML, repository and browser.

```sh
python tools/narrate.py datasets/short_sample.tsv
python tools/narrate.py datasets/short_sample.tsv --generate 0
```

The first command estimates uncached characters without making requests. The second builds from cache only. To authorize paid generation, replace zero with your maximum uncached character count for that invocation. Billing depends on your plan. Generation sends the spoken lines to ElevenLabs. Only use lesson text you can share with the service. Defaults are Alice and George using Multilingual v2. Override with `--voice1 ID --voice2 ID`. Both routes and both narrators for the shared conclusion are included. Keep the ignored `narration/cache` directory to reuse paid clips. The generator writes both files under `narration/`. The generated HTML starts with its bundled lesson on every reload. Back up the HTML and JSON separately before changing voices or regenerating the same lesson name.
