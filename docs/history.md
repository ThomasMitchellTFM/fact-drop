# Fact Drop release history

These notes describe previous releases. See the [current rules and controls](../README.md) for classroom use.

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
