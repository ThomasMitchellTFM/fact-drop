from browser import BrowserCase, ROOT


class GameTests(BrowserCase):
    def test_live_start_pause_and_resume(self):
        self.start()
        self.assertEqual(self.js("[lesson.facts.length,finishTarget]"), [4, 25])
        self.page.click("#play")
        self.page.wait_for_function("elapsed > .1")
        self.assertEqual(self.js("phase"), "branchScenario")
        self.assertIn("Pause", self.page.inner_text("#play"))
        self.press("Space")
        paused = self.js("[elapsed,carZ]")
        self.page.evaluate("() => new Promise(resolve => requestAnimationFrame(resolve))")
        self.assertEqual(self.js("[elapsed,carZ]"), paused)
        self.press("Space")
        self.assertTrue(self.js("playing"))

    def test_imports_and_legacy_dialogue(self):
        self.start(controlled=True)
        for name, size in [("sample", 33), ("short_sample", 4)]:
            path = ROOT / "datasets" / (name + ".tsv")
            self.page.click("#edit")
            self.page.set_input_files("#fileInput", path)
            self.page.wait_for_function("text => $('tsv').value.trim() === text",
                                        polling=50, arg=path.read_text(encoding="utf-8").strip())
            self.page.click("#apply")
            self.assertEqual(self.js("lesson.facts.length"), size)
        self.assertTrue(self.js("source.trim() === SAMPLE.trim()"))
        self.load("Legacy\nA\tDefinition\t\tSecond\tFirst")
        self.page.click("#play")
        for expected in ["term", "dialogue", "dialogue", "flight", "gap", "done"]:
            self.press("ArrowRight")
            self.assertEqual(self.js("phase"), expected)
            if expected == "dialogue":
                self.assertIn(self.js("read.text + read.speaker"), ["Second2", "First1"])
        self.assertEqual(self.js("[finishTarget,revealed.size]"), [0, 1])

    def test_parser_contract(self):
        self.start(controlled=True)
        row = "A\tB\t@branch\tWhy\tX\tY\tboth\tTest\tResult\t=\t=\tTakeaway"
        self.assertEqual(self.js("""s => {
            const b = parseTSV(s).facts[0].branch;
            return [b.preferred,b.tests,b.outcomes]
        }""", "\ufeffTitle\r\n" + row), ["both", ["Test"] * 2, ["Result"] * 2])
        self.assertEqual(self.js("s => parseTSV(s).facts.length", "T\n" + "a\tb\n"*40), 40)
        for bad in ["T", "T\na", "T\nA\tB\t@branch", "T\n" + row.replace("both", "3"),
                    "T\n" + "a\tb\n"*41]:
            self.assertTrue(self.js("s => {try {parseTSV(s)} catch {return true}}", bad))

    def test_balanced_pools_and_finish_limits(self):
        self.start("multi", controlled=True)
        self.assertEqual(self.js("finishTarget"), 10)
        self.js("""() => {
            for(let n=1;n<=40;n++) for(let b=0;b<=n;b++){
                lesson.facts=Array.from({length:n},(_,i)=>({branch:i<b}));
                if(!canMulti()) continue;
                initPool();
                const expected=n-b%2-(n-b)%2;
                if(order.length!==expected || new Set(order).size!==expected)
                    throw Error('bad pool '+n+'/'+b);
                for(let i=0;i<expected;i+=2){
                    if((order[i]<b)!==(order[i+1]<b)) throw Error('unpaired turn');
                }
            }
            finishTarget=10000;
            for(let left=5;left<=10000;left+=5){
                elevationGained=finishTarget-left;
                if(trophyLevel()!==(left<=20 ? left/5-1 : -1)) throw Error('trophy '+left);
                for(let i=0;i<4;i++) if(allowedRisk(i)!==(i*5<left)) throw Error('road '+i);
            }
        }""")

    def test_branch_routes_and_scoring(self):
        self.start(race="pass", controlled=True)
        # Exercise both mappings of physical side to narrator and both landing outcomes.
        self.assertEqual(self.js("""() => {
            motion=0;
            const facts=lesson.facts;
            let cases=0;
            for(const fact of facts) for(const preferred of ['1','2','both'])
            for(const mapping of [[0,1],[1,0]]) for(const side of [0,1])
            for(const roll of [0,.99]){
                const b={...fact.branch,preferred};
                lesson.facts=[{...fact,branch:b}];
                reset(); toggle(); branchSideOrder=mapping;
                for(let i=0;i<4;i++) next();
                const claim=mapping[side];
                $('choiceBox').children[side].click();
                if(read.text!==b.tests[claim]) throw Error('wrong experiment');
                next(); next();
                if(read.text!==b.outcomes[claim]) throw Error('wrong outcome');
                next();
                if(phase!=='branchOutcome'||currentFork.goodSide) throw Error('spoiler');
                read.done=true; next();
                if(read.text!==b.conclusion) throw Error('missing synthesis');
                read.done=true; next();
                const supported=preferred==='both'||Number(preferred)===claim+1;
                if(supported){
                    let calls=0;
                    const random=Math.random;
                    Math.random=()=>{calls++;return roll};
                    chooseRisk(1);chooseRisk(1);
                    Math.random=random;
                    if(calls!==1) throw Error('expected one roll');
                }
                if(phase!=='definition'||elevationGained!==(supported&&roll>0?10:0))
                    throw Error('score or review');
                next();next();next();next();
                if(revealed.size!==1||phase!=='done') throw Error('missing rank');
                cases++;
            }
            return cases;
        }"""), 96)

    def test_team_handoff_and_win_after_review(self):
        self.start("multi", controlled=True)
        self.js("""() => {
            window.first=player;
            motion=0;
            window.supportedTurn = () => {
                for(let i=0;i<4;i++) next();
                chooseRoute(branchSideOrder.indexOf(+lesson.facts[active].branch.preferred-1));
                next(); next(); read.done=true; next(); read.done=true; next();
            };
            toggle(); supportedTurn();
        }""")
        self.press("3")
        self.assertEqual(self.js("phase"), "riskChoice")
        self.js("Math.random = () => .99")
        self.press("1")
        self.assertEqual(self.js("elevationGained"), 5)
        self.js("next();next();next();next();motion=1;step()")
        self.assertEqual(self.js("phase"), "handoff")
        self.js("for(let i=0;i<48;i++) step()")
        self.assertEqual(self.js("[player===1-first,phase,elevationGained,revealed.size]"),
                         [True, "branchScenario", 0, 1])
        self.js("motion=0; supportedTurn()")
        self.press("2")
        self.assertEqual(self.js("[phase,teams[first].score,elevationGained]"),
                         ["definition", 5, 10])
        self.js("next();next();next();next()")
        self.assertEqual(self.js("[phase,raceWinner===player+1,revealed.size]"),
                         ["done", True, 2])
        self.page.click("#restart")
        self.assertEqual(self.js("[...teams.map(t=>t.score),routeHistory.length,revealed.size]"),
                         [0, 0, 0, 0])
