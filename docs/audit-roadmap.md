# Fact Drop audit and development roadmap

**Baseline:** v6.1 at `d0721b9`. This is a working record for maintainers. Update the status and link the relevant regression test or decision when changing an item. The next product decision is whether to offer an equal-turn race alongside the current first-to-target rule.

## Classroom constraints

Keep a single teacher-controlled browser, shared screen, keyboard and mouse. Preserve direct local use and static GitHub Pages hosting. Keep the playable HTML self-contained and the [development tests](../tests/README.md) separate. Preserve legacy TSV, silent playback, independent team worlds, fixed ranking order and the distinction between a scientific hypothesis and driving luck. No student accounts or individual devices are necessary.

## Findings from the nine-commit history

The initial app in `2e0b91a` supported ranking and narration. The historical sample in `a4b7a64` and branching in `cb903f6` established two important compatibility cases. Evidence-driven falls, blank pronunciation and thinking time followed in `4b284da`, `eda2514` and `229c283`. Sound and elevation in `9d5ea34` and teams and races in `d0721b9` added more phase-dependent behavior. The final source packed about 105 KB into 212 logical lines. The startup, review, keyboard and animation paths were particularly prone to drifting apart.

At baseline, 96 controlled branch cases, 8,570 multiplayer pool allocations and 8,000 finish-road checks passed. The existing arithmetic and ordering constraints are worth retaining. Successful landings add 5, 10, 15 or 20 m. The corresponding expected awards are 4, 6, 6 and 4 m. The recommended target rounds six metres per eligible turn to a multiple of five, with a minimum of five for races. It does not estimate lesson length.

## Confirmed findings and changes in the stabilization PR

Ratings reflect classroom impact at baseline. Effort and regression risk refer to the limited correction shown here. Test names refer to the modules under [tests](../tests/).

| ID | Severity | Benefit | Effort / risk | Evidence and response |
|---|---|---|---|---|
| B01 | High | Very high | Medium / low | All 28 sampled single-player views overlapped the score at each of 1024×768, 1280×720 and 1366×768. The Force conclusion lost “is not”. Shared score space now protects both modes. See `test_caption_space`. |
| B02 | Medium–high | High | Medium / medium | A Road 2 miss reached Road 1 exactly. Misses now fall short of every deck, including the subsequent forward drift. Odds and scores are unchanged. |
| B03–04 | Medium–high | High | Low / low | Held keys skipped claims and a Right Arrow could restart protected speech. Ignore shortcut repeats and share advance guards. Paused speech can still resume. |
| B05, B14 | Medium | High | Low / medium | Rollover could repeat the last explanation immediately. The multiplayer update also lost the restart safeguard. Swap within the first pair when needed, preserving typed pairs. A single retained question must repeat. |
| B06, B13 | Medium | Medium | Low / low | Reviewing a rank with three seconds left displayed a full paused timer. Leaving a final review rang the finish chime. Render existing timer and result state separately from entry actions. |
| B07–08 | Medium | High | Low / low | Opening a deliberately imported historical sample reverted to a new sample. Failed saves silently lost changes on reload. Honor saved TSV and warn on session-only storage. |
| B09 | Medium | Medium | Low / low | “Weaker route” appeared under the next active turn. Clear transient driving messages when a fact starts. |
| B10 | Medium | High | Low / low | A typo such as `@brnch` became dialogue and removed a scoring turn. Preview counts and warn about suspicious rows, duplicate terms and misplaced reuse markers. Preserve legacy dialogue. |
| B11 | Medium | High | Medium / medium | Simulated missing voices could select an online replacement. Saved voices now fall back to captions. Local-only mode also filters previews. No actual transmission was measured. |
| B12, B15 | Low–medium | Medium | Low / low | Custom races could promise targets after the sole branch was omitted. Clarify review-only sessions, public scores and the two distinct sample files. |
| I01, I03, I07–12 | Improvement | High | Mixed | Added browser CI, display quality caps, per-draw geometry caches, shared obstacle and polygon routines, recovery from partial speech events, Replay line, visible pause, optional term flight, TSV preview and round-aware teacher log. Keep validating on classroom devices. |

## Decisions and remaining work by phase

### 1. Classroom reliability and test coverage

**High benefit, low risk.** The first pass is in this PR. Keep [the browser tests](../tests/README.md) green. Before a release, try a real local voice, a missing saved voice, offline file opening, Pages hosting, projector zoom at 125% and 150%, and the longest authored questions. Verify that a teacher can pause, review, resume and use fullscreen with the controls hidden. Add end-to-end coverage of full automated cycles, one-pass ties and real voice interruptions where practical.

**Follow-up on B01 and B11.** Ranking, captions and elevation now occupy separate grid columns. The classroom suite includes the 1100×675 projector example in both modes and checks that the toolbar stays on one row. Settings pauses the session and restores the teacher’s previous play state. Optional music follows playback and softens during narration.

**Projector regression after PR #2.** Wider system fonts made the toolbar wrap at 1024, 1100 and 1280 pixels. A fractional stage height could also leave part of the last canvas row from the previous frame. The controls now leave room for wider text and the renderer uses the rounded canvas dimensions. See `test_toolbar_with_wider_system_font` and `test_drawing_matches_uncached_world_and_preserves_state` in [the classroom suite](../tests/test_classroom.py).

The [offline narration workflow](../README.md#optional-elevenlabs-narration) adds local recording packs and standalone lessons. Check new TSV fields against the generator as well as the player. Keep browser speech and timed words available for missing clips. Automated tests use simulated audio for recording events. Verify real recordings, projector audio levels and fullscreen controls on the teaching device before class.

Both games can now [share timed recordings through a private S3 bucket](voice-cache.md). Keep the v1 storage contract and its tests aligned with Knowledge Run. Classroom playback remains offline.

### 2. Fair competition (I02)

**High benefit, medium effort and risk.** The current documented rule intentionally ends a race without a response turn. If identical teams always choose a supported claim and try Road 2 at the sample 10 m target, the opener wins before the other team plays 60% of the time. With independent repeated attempts the opener wins eventually with probability 1 / (2 − 0.6), about 71.4%. Random starting assignment distributes the advantage. One pass gives equal turns today.

Consider an optional balanced race. Finish the current pair, compare scores, then declare a draw or play paired tiebreakers. Decide how to handle a responding team that needs to exceed an opponent's score when the trophy currently disables higher roads. Test both starters, mixed lessons, misses, overshoot and review before announcing a winner. With just two retained questions, forbidding immediate repeats fixes each team's question across rounds. Consider a different repeat policy if teacher feedback favors variety.

### 3. Performance and maintainability (I03, I04, I07, I08, I12)

**High benefit, medium to high effort and risk.** In the original headless Chromium sample, doubling pixel density at 1920×1080 reduced fork rendering from about 56 to 23 fps. A synthetic increase from 10 to 1,000 past entries raised median draw time from 4.3 to 37.4 ms. These are baseline comparisons on a shared host. The new cache scopes repeated lookups to a single world and draw. Historical maps still grow. Profile real devices before adding automatic quality selection, distant geometry reduction or history compaction.

Migrate phase actions incrementally. Start with shared dialog pause and restoration, then one authoritative team score and explicit world parameters for drawing. Protect each change with a failing test first. Investigate shortening a handoff if neither car is in frame. Exercise real boundary callbacks, late starts and interruptions across browsers before changing further speech timing.

### 4. Teacher workflow (I05, I09–11)

**High benefit, medium effort and risk.** Accelerated simulations with default timed captions, immediate choices and forced successful landings took about 5 minutes 19 seconds for the embedded single-player pass and 35 minutes 10 seconds for the 33-fact lesson. The two-team sample race could end in 83 seconds. Discussion, voices and luck can change these substantially.

Consider selecting a subset of concepts, estimating lesson duration, ending early with existing ranks intact and confirming destructive restarts. Explore a less punitive loss overlay, a presentation preset, long-caption guidance and a private log summary. Review ambiguous prompts such as the dependent-variable question in the longer lesson with the teacher before changing curriculum content.

### 5. Educational development (I06)

**Potentially high benefit, medium to high effort and risk.** All four embedded terms and 25 of the longer lesson's 33 terms appeared somewhere in the authored branch fields before formal retrieval. Consider delayed retrieval, a retrieval-first option or a later misconception review. Keep the selected hypothesis visible during prediction if there is enough space. An optional alternative-route investigation after synthesis should use the unused authored test and outcome without a second roll, score or rank. Preserve local branching and one shared scientific conclusion. Pilot cooperative targets separately.

## Evidence limits

Original checks used Chromium 156, a local HTTP origin, controlled randomness, accelerated time and simulated speech callbacks. The cloud browser blocked local file URLs and had no usable installed speech voices. Neither real classroom hardware nor a live Pages deployment was benchmarked. The test suite is designed for repeatability and covers a subset of the exploratory audit.
