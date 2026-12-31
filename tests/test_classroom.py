from browser import BrowserCase


class ClassroomTests(BrowserCase):
    def test_caption_space(self):
        self.start(controlled=True)
        self.page.emulate_media(reduced_motion="reduce")
        for width, height in [(1024, 768), (1100, 675), (1280, 720), (1366, 768), (1920, 1080)]:
            self.page.set_viewport_size({"width": width, "height": height})
            with self.subTest(size=(width, height)):
                self.js("""() => {
                    for (mode of ['single','multi']) {
                        reset();
                        for(let index=0;index<4;index++){
                            active=index;
                            branchSideOrder=[0,1]; selectedClaim=0;
                            for(phase of [...BRANCH_PHASES,'riskChoice']){
                                if(phase==='riskChoice') paintRisk(); else paintBranch();
                                updateControls();
                                const card=$('caption').getBoundingClientRect();
                                const ranks=$('rankPanel').getBoundingClientRect();
                                const panel=$('elevationPanel').getBoundingClientRect();
                                if(!card.width || card.left-ranks.right<10 || panel.left-card.right<10 ||
                                    card.bottom>$('stage').getBoundingClientRect().bottom ||
                                    $('caption').scrollWidth > $('caption').clientWidth)
                                    throw Error([mode,phase,active,card.left,card.right,panel.left]);
                                if ($('controls').offsetHeight>60)
                                    throw Error('Toolbar wrapped in ' + phase);
                            }
                        }
                    }
                }""")

    def test_toolbar_with_wider_system_font(self):
        self.start(controlled=True)
        # Some Linux desktops use wider button labels than the cloud browser.
        self.page.add_style_tag(content="#controls { font-family: 'DejaVu Sans', system-ui }")
        self.page.click("#play")
        for width in (1024, 1100, 1280):
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": 675})
                self.assertTrue(self.js("""() => {
                    const buttons = [...$('controls').querySelectorAll('button')];
                    return buttons.every(b => b.offsetTop === buttons[0].offsetTop)
                        && $('controls').scrollWidth <= $('controls').clientWidth;
                }"""))

    def test_settings_pause_and_restore(self):
        self.start(controlled=True)
        self.page.click("#play")
        self.js("step(200)")
        before = self.js("[phase,elapsed,read.index,carZ]")
        self.page.click("#settingsOpen")
        self.assertFalse(self.js("playing"))
        self.press("ArrowRight")
        self.press("h")
        self.js("step(200)")
        self.assertEqual(self.js("[phase,elapsed,read.index,carZ]"), before)
        self.assertTrue(self.page.is_visible("#controls"))
        self.page.click("#settingsDone")
        self.page.wait_for_function("playing", polling=30)
        self.press("Space")
        self.page.click("#settingsOpen")
        self.page.click("#soundSettings")
        self.press("Escape")
        self.page.wait_for_function("!$('settingsEditor').open", polling=30)
        self.js("step(200)")
        self.assertFalse(self.js("playing"))
        self.assertEqual(self.js("[phase,elapsed,read.index,carZ]"), before)

    def test_optional_music_without_effects(self):
        self.start(controlled=True)
        self.assertEqual(self.js("[musicEnabled,sfxEnabled]"), [0, 0])
        self.page.click("#settingsOpen")
        self.page.click("#soundSettings")
        self.page.select_option("#musicEnabled", "1")
        self.page.locator("#musicVolume").press("ArrowRight")
        self.assertEqual(self.page.inner_text("#musicVolLabel"), "35%")
        self.page.click("#settingsDone")
        self.page.click("#play")
        self.page.wait_for_function("audioCtx?.state==='running'", polling=30)
        self.js("step()")
        self.assertEqual(self.js("[musicLevel,musicStep,audioMaster.gain.value]"), [.35, 1, 0])
        self.js("voice=1;step()")
        self.assertTrue(self.js("musicLevel > 0 && musicLevel < .35"))
        self.page.click("#settingsOpen")
        self.js("step()")
        self.assertEqual(self.js("musicLevel"), 0)
        self.page.reload()
        self.assertEqual(self.js("[musicEnabled,musicVolume,sfxEnabled]"), [1, 35, 0])

    def test_hold_and_protected_advance(self):
        self.start(controlled=True)
        self.page.click("#play")
        for key, expected in [("Space", ["branchScenario", False]),
                              ("ArrowRight", ["branchOpenThink", True])]:
            for _ in range(4):
                self.page.keyboard.down(key)
            self.page.keyboard.up(key)
            self.assertEqual(self.js("[phase,playing]"), expected)
        for _ in range(3):
            self.press("ArrowRight")
        self.press("1")
        self.press("ArrowRight")
        self.press("ArrowRight")
        self.js("window.restarts=0;resumeReading=()=>window.restarts++;void 0")
        self.press("ArrowRight")
        self.assertEqual(self.js("[phase,restarts]"), ["branchOutcome", 0])
        self.press("Space")
        self.press("ArrowRight")
        self.assertEqual(self.js("[phase,playing,restarts]"), ["branchOutcome", True, 1])

    def test_review_restores_countdown_and_does_not_replay_finish(self):
        self.start(controlled=True)
        self.js("""() => {
            toggle(); revealed.add(order[1]); renderRanks();
            for(let i=0;i<4;i++) next();
            chooseRoute(0);next();motion=0;
            for(let i=0;i<102;i++) step();
            toggle();
        }""")
        display = "[phase,playing,elapsed,$('captionTag').textContent,$('timerFill').style.transform]"
        before = self.js(display)
        self.assertIn("3s", before[3])
        self.page.click(".rank.revealed")
        self.press("Space")
        self.assertEqual(self.js(display), before)
        self.js("window.sounds=[];sfx=name=>sounds.push(name);finish()")
        self.page.click(".rank.revealed")
        self.press("ArrowRight")
        self.assertEqual(self.js("sounds"), ["finish"])

    def test_round_boundary_and_restart(self):
        self.start("multi", controlled=True)
        self.js("""() => {
            Math.random=()=>.99;
            reset();
            const old=order[0];
            reset();
            if(order[0]===old) throw Error('same restart');
            order=[3,2,1,0]; nextCycle();
            if(order[0]===0||new Set(order).size!==4) throw Error('same fact after rollover');
            teams[player].message='Weaker route'; toggle();
            if($('teamScores').innerText.includes('Weaker')) throw Error('stale feedback');
        }""")

    def test_missed_jumps_clear_all_roads(self):
        self.start(race="pass", controlled=True)
        self.js("""() => {
            for(let i=0;i<4;i++){
                reset(); toggle();
                for(let j=0;j<4;j++) next();
                chooseRoute(branchSideOrder.indexOf(+lesson.facts[active].branch.preferred-1));
                next();next();read.done=true;next();read.done=true;next();
                Math.random=()=>0;
                chooseRisk(i);
                for(let j=0;j<200 && phase!=='branchFall';j++) step(250);
                if(phase!=='branchFall') throw Error('missing fall');
                const front=currentFork.riskFailPose.z+8+2;
                if(front>=riskJump.n*CHUNK) throw Error('hit deck '+i);
                for(let j=0;j<18;j++) step(250);
                if(phase!=='definition'||elevationGained!==0) throw Error('bad respawn');
            }
        }""")

    def test_review_only_hint(self):
        self.start("multi", controlled=True)
        self.load(self.js("SAMPLE.split('\\n').slice(0,2).join('\\n')") + "\nA\tB\nC\tD")
        self.page.click("#modeOpen")
        self.page.select_option("#raceMode", "custom")
        self.assertIn("review pass", self.page.inner_text("#raceHint"))
        self.page.click("#multiMode")
        self.assertEqual(self.js("[finishTarget,order.length]"), [0, 2])

    def test_display_settings_and_replay(self):
        self.page.add_init_script("Object.defineProperty(window,'devicePixelRatio',{value:2})")
        self.start(controlled=True)
        self.assertEqual(self.js("cv.width"), 2560)
        self.page.click("#settingsOpen")
        self.page.select_option("#graphics", "1")
        self.assertEqual(self.js("cv.width"), 1280)
        self.page.select_option("#flightTime", "0")
        self.page.click("#settingsDone")
        self.load("Lesson\nTerm\tDefinition text to read out loud")
        self.page.click("#play")
        self.js("for(let i=0;i<4;i++) step(250)")
        self.press("Space")
        self.assertTrue(self.page.is_visible("#paused"))
        self.page.click("#replay")
        self.assertEqual(self.js("[playing,elapsed,read.index,phase]"), [True, 0, 0, "definition"])
        self.press("ArrowRight")
        self.press("ArrowRight")
        self.assertEqual(self.js("[phase,revealed.size]"), ["gap", 1])

    def test_drawing_matches_uncached_world_and_preserves_state(self):
        self.start("multi", controlled=True)
        self.js("""() => {
            const initial=player;
            for(let i=0;i<2;i++) {
                const w=teams[i].world;
                w.z=78*20+8;
                w.offsets.set(10, 5+i*10);
                w.forks.set(2,{n:2,offset:0,goodSide:i?1:-1,endChunk:3});
            }
            useWorld(player,teams[player].world);
            function compare() {
                drawScene();
                const expected=cv.toDataURL();
                draw();
                if(cv.toDataURL()!==expected) throw Error('geometry changed');
                if(player!==initial || forks!==teams[initial].world.forks || drawing)
                    throw Error('world leaked');
            }
            compare();
            afterFact();elapsed=1;compare();
            // Cover the rounded-up last pixel row even when the toolbar fits.
            cv.style.height='617.75px';
            resize();
            compare();
        }""")
