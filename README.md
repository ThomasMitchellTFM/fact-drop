# Fact Drop v6.1 — Trophy Race

A self-contained classroom activity for evaluating competing claims, testing predictions, correcting misconceptions and consolidating essential facts. The car follows a procedurally rendered stunt course. Two narrators present claims, and the class chooses which one to investigate. Both routes lead to the same verified fact, but the roadways remain separate: the weaker path ends, and the car respawns on the preferred road after the evidence is explained.

## Run the game

Open `index.html` in a modern desktop browser (Chrome or Edge recommended). No installation, web server, JavaScript library, API key or account is needed. For offline speech, choose locally installed voices. The included four-fact **Forces and Motion — Trophy Race Test** lesson is also embedded in the HTML. Select **Load / edit TSV → Sample lesson** to restore it if an older lesson is saved.

For GitHub Pages, place `index.html` in the root of the repository's publishing branch. Commit and push; an existing Pages deployment will update automatically. `sample.tsv` and this README can be committed alongside it.

## Game modes

At launch, choose **Single player** or **Two teams**. Each player can select a different car/road color scheme (blue/green, orange/violet, red/gold or teal/blue). **Game mode ⚙** opens the same menu during a session; selecting a mode starts a new run and clears previous scores and rankings. Cancel keeps the current run.

In two-team mode, the starting player is randomly selected. Teams alternate after each complete fact, including its investigation, optional elevation challenge, review and ranking animation. They receive different questions within each round. Both elevation totals and the verified ranking stay visible. Cars retain independent road systems and a 2.35-second aerial camera sweep connects their locations (skipped if car motion is off). Both teams use the same teacher-controlled screen and keyboard.

### Finish line

Choose **Recommended target**, **Custom elevation** (5–10,000 m in multiples of 5), or **One pass (no target)** in the game mode menu. The recommended target is 6 m times the number of branching opportunities per player, rounded to the nearest 5 m (minimum 5 m). This uses the best ordinary expected gain per supported claim, not a prediction of the exact length of the race. For four branching facts, the recommendation is 10 m in multiplayer and 25 m in single-player. The right-hand scorebug shows the finish target.

In a race, the first player to reach the target on a successful jump wins. The trophy is placed on the lowest road sufficient to reach the target; all higher roads and their controls are disabled. Lower roads remain available. Misses do not win or subtract elevation. The winning fact still receives its term review and joins the ranking before the result is shown; the other team does not receive a response turn. If the first pass ends without a winner, a new shuffled round begins with the same included facts and cumulative scores. Previously revealed ranks remain visible; repeats review the same rank. A race may finish before all included facts have been reviewed. One-pass mode retains the old final-score contest, with a draw if scores are equal.

### Balanced datasets

For two teams, branching and conventional facts are separately shuffled and paired. If either group has an odd count, one random fact from that group is omitted for the entire run; this may omit two rows in a mixed dataset with both counts odd. The ranking shows only retained facts, in their original relative order. Each full round offers equal numbers of scored and review-only turns to both teams, though question difficulty and luck can differ. Two-team mode requires at least two facts of the same type; otherwise choose single player. If a newly loaded dataset cannot support two teams, the mode returns to single player. With no retained branching facts, a target race is unavailable and the session is a one-pass review. Choose an even number of similarly challenging branching facts for the cleanest competition. Restart clears the scores, selects a new starting player and randomly chooses any omissions again.

## A round

1. Narrator introduces a situation. After the narration finishes, the scenario stays visible while the class considers its own explanations (10 seconds by default, adjustable via **Before claims**). Neither claim is shown or spoken during this period. Then each narrator states a competing claim.
2. Both claims appear together. The car approaches a fork, slowing and holding at the junction if necessary. Vote as a class and click a card or press **1** for left / **2** for right. Claim placement is shuffled separately for each concept.
3. The car follows the selected route. The narrator presents a thought experiment or evidence test, then the class gets prediction time.
4. The predicted/observed outcome is explained. A shared conclusion states the reliable science, regardless of the selected path.
5. After the outcome and shared conclusion have finished narrating, a supported claim unlocks up to four elevated landing roads. Near the finish, the trophy marks the safest winning road and higher roads are unavailable. Choose a route with keys 1–4 or click its card. The chosen road has its own one-time miss probability. Successful landings add elevation; missed landings fall and respawn with no gain. Weaker claims skip the elevation challenge and run out of road. Either claim qualifies when the author marks `both`. WASTED remains visible for 3.5 seconds by default (adjustable).
6. The definition appears, then the term is revealed after the existing guessing delay. Optional alternating dialogue follows, and the term floats into its fixed rank. Only verified lesson facts enter the ranking.

Both roads are deliberately neutral until the explanation is complete: no red/green answer cues or premature failure animation. Elevation gained is the public game score, independent of scientific correctness. There is no loss of previously gained elevation or verified facts, and no immediate repeated question after a fall (later race rounds may repeat facts). The outcome and conclusion still explicitly correct the misconception. The car has ordinary scripted stunt obstacles outside fork segments; those are not correctness signals. The game never invents evidence or changes the science based on the selected path.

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

Rows without `@branch` in column 3 use the original v3 flow. Mix branching and conventional rows freely, e.g. three major misconceptions and five simpler vocabulary items. Blank dialogue cells preserve speaker position but are skipped. Data is stored in the browser when you load a lesson; select **Sample lesson** to replace the editor text, then **Load lesson** to apply it.

## Keep dataset size manageable

The route choice is local to each fact, not a permanent story state. The car continues on the preferred physical roadway, rather than merging both roads, but the next concept is independent of previous decisions. With 10 branching facts there are 20 local routes, not 1,024 authored story paths. A single shared experiment can be reused with `=`. Do not write different endings for combinations of earlier choices. If you want a narrative, make every concept a stage in a common mission and write conclusions that make sense from either route. Vary which speaker is more accurate. A partially correct claim may need an additional condition or a more complete explanation rather than a simple negation.

For a thought experiment, use a concrete scenario, a counterfactual or a prediction, then a clear scientific outcome. Separate the question from the explanation so the students can predict before seeing the answer. Avoid making the shared conclusion depend on which claim was picked. Use concise sentences to keep narration and captions readable.

## Controls

| Control | Function |
|---|---|
| Space | Start / pause / resume |
| 1 / 2 | Pick left / right at a fork |
| 1 / 2 / 3 / 4 | Pick an elevation road when the challenge appears |
| Right arrow | Advance one stage (cannot bypass choosing a route, ongoing outcome/conclusion narration, or jump/fall resolution) |
| F | Toggle fullscreen |
| H | Hide/show the controls |
| Restart | Clear shared ranks, both elevation totals, teacher log and reshuffle |
| Game mode ⚙ | Choose single player or two teams and colors; applying starts a new run |
| WASTED time | 2, 3.5 (default), 5, or 7 seconds of visible loss overlay |
| Before claims | 10 seconds by default after the scenario narration; 5/15/20/30 seconds, Manual (teacher advances), or Off (original behavior). Separate from the post-test prediction time. |
| Think time | 8 seconds by default after the test is read; 4/12/20 seconds or Manual (teacher advances) |
| Read time / Answer delay | Original definition reading and guessing settings |
| Float time | Time for term to move to its rank |
| Announcer / Reading speed | Narration and word timing |
| Car speed | Off / Slow / Normal / Fast (Off skips the route animation) |
| Voices | Choose and preview two distinct voices |
| Teacher log | Private in-session record of selected narrator and author's preferred claim; open only when not projecting |
| Load / edit TSV | Paste, import, edit or export TSV |

Click a revealed term to review its definition. Click Next or Play to return to the active stage. The log and elevation total are cleared when restarting or loading a lesson. It is not a grade, and it is not persisted across reloads.

## Limitations

- Scripted 3D-style canvas animation, not a physics simulation; both paths look equally viable until the shared conclusion; the weaker path then terminates, followed by a scripted fall and respawn. Thought experiments are narrated, not separately animated simulations.
- Browser speech synthesis depends on voices installed/available on the device. Online voices may send the text to the browser's speech provider. Local voices or timed silent captions work without an online AI service. Exact word synchronization depends on speech boundary events.
- This version is designed for teacher-controlled whole-class use, not simultaneous student devices. No student accounts, network multiplayer, or adaptive AI are included. Two-team mode is local, alternating and teacher-controlled.
- Long captions scroll. Short statements and experiments work best on a classroom display.

## v5.1 maintenance update

Underscore runs are spoken as “blank” by either narrator, and the car word captions follow the normalized speech. Main captions and TSV text remain unchanged. Rear lights are enlarged and moved behind the body to reduce clipping. No schema changes.

## v5.2 independent thinking update

The new **Before claims** setting is saved locally. During this silent stage the car continues driving at the selected speed, the scenario remains on screen, and students can propose their own explanations before the narrators narrow the discussion to two claims. Next / Right arrow advances to claim 1 immediately; Pause freezes the timer and car. Manual waits indefinitely until the teacher advances. Off skips the stage. No changes to the TSV format. For the best open-ended discussion, write the scenario as a question without revealing the candidate answers.

## v5.3 — Sound and route feedback (historical timing)

- Original synthesized Web Audio effects for starting, decisions, thinking countdowns, jumps, landings, block impacts, answer reveals, fact unlocks, falls, respawns and lesson completion.
- Quiet optional engine sound; effects are attenuated during narration. Sound settings persist locally.
- Optional WASTED overlay appears only after the investigation and conclusion, during a fall. No points or facts are lost. Respawn follows after about 2 seconds. Motion Off still bypasses the fall.
- Sound settings allow disabling effects, changing volume, disabling engine audio, disabling the loss overlay and previewing the unlock chime.
- No external audio files, API keys, dependencies or TSV changes. Existing browser narrators remain unchanged. Audio requires a browser supporting Web Audio and a user interaction.

## v5.4 — Luck and random driving mishaps (historical; replaced by v5.5)

- The **Miss chance** control sets a probability of 0, 5, 10, 20 (default), 30, 50, 75 or 100% per defensible branch choice, sampled once after its shared conclusion. 100% is useful for testing; 0% restores v5.3 behavior. The setting persists locally.
- A weaker claim always leads to its existing fall. A preferred claim (or either claim when the author marks `both`) may instead produce a missed landing; the valid road remains intact, but the car drifts off the side of the landing.
- The WASTED screen distinguishes `BAD LUCK — CLAIM SUPPORTED` from `REROUTING — FOLLOW THE EVIDENCE`. The car respawns on the preferred road, and the fact is unlocked normally. No score or knowledge is lost. The overlay and sound toggles remain independent.
- Random misses are limited to branch resolutions, not conventional fact rows or ordinary jumps. Car speed Off skips the driving animation. The teacher log records the scientific choice separately from the driving outcome. No TSV changes, multiplayer, or new voice engine.

## v5.5 — Elevation challenge

The old automatic **Miss chance** roll is replaced by a choice of four actual elevated roadways. The elevation challenge occurs only after the evidence and synthesis have finished reading, and before the definition/term review.

| Road | Elevation gain on landing | Miss probability | Success probability |
|---|---:|---:|---:|
| 1 — Low | +5 m | 20% | 80% |
| 2 — Mid | +10 m | 40% | 60% |
| 3 — High | +15 m | 60% | 40% |
| 4 — Max | +20 m | 80% | 20% |

- Choose by clicking a card or pressing 1–4. The car approaches the jump and waits for a choice. Each choice rolls once, and unused landing roads disappear when the route resolves. On a successful landing the next stretch of road is raised to the selected height. On a miss the car falls and respawns on the regular road.
- **Total elevation gained** is cumulative successful bonus ascent, not net altitude above sea level. Ordinary descending stunts do not subtract from it. A miss and a weaker answer add zero; previous elevation is retained. Restart or loading a different lesson resets the score. The teacher log records the chosen route and gain.
- **WASTED time** is independent of the fall animation, with 3.5 seconds visible by default, selectable 2/3.5/5/7 seconds. Turning WASTED off retains the shorter fall animation. Car speed Off skips animation and still resolves the chosen elevation attempt.
- Both successful and failed jumps lead to the ordinary term/definition review. Correctness, driving luck, and the verified facts remain separate. No change to TSV schema or voice engine. Multiplayer was added in v6.0.

## v6.0 — Local multiplayer

- Startup mode selection and four selectable color schemes.
- Alternating turns after completed fact reveals; different facts from one shared shuffled dataset.
- Persistent two-team scorebug, active-player indicator, independent world state and a shared ranking.
- Aerial camera handoff, final winner/draw screen, team-aware teacher log.
- No TSV changes, neural voices, additional dependencies or network service.

## v6.1 — Trophy race

- Recommended or custom elevation target, plus optional one-pass mode.
- Random omission of surplus facts and randomized starting team.
- Repeated balanced rounds until the target is reached, shared persistent verified ranks.
- Trophy on the lowest sufficient landing road; higher-risk alternatives disabled in both mouse and keyboard controls.
- Four-concept sample TSV and no schema change.
