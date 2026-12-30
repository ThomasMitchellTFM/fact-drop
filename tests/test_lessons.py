from browser import BrowserCase


class LessonTests(BrowserCase):
    def test_preview_warnings_and_line_numbers(self):
        self.start(controlled=True)
        self.page.click("#edit")
        row = "A\tB\t@branch\tWhy\tX\tY\tboth\t=\tResult\t=\t=\tTakeaway"
        self.page.fill("#tsv", "\nTitle\n"+row+"\n"+row.replace("@branch", "@brnch"))
        info = self.page.inner_text("#lessonPreview")
        for expected in ["1 branching", "Line 3 uses =", "Line 4 repeats", "dialogue"]:
            self.assertIn(expected, info)
        self.page.fill("#tsv", "\nTitle\nA")
        self.page.click("#apply")
        self.assertIn("Line 3", self.page.inner_text("#error"))
        self.page.click("#insertTab")
        self.assertIn("\t", self.page.input_value("#tsv"))

    def test_persistence_and_storage_denial(self):
        self.start(controlled=True)
        self.load("Imported\nA\tB")
        self.page.reload()
        self.assertEqual(self.js("lesson.title"), "Imported")
        self.page.click("#singleMode")
        self.js("""() => {
            Storage.prototype.setItem = () => { throw new DOMException('Denied','SecurityError') };
        }""")
        self.load("In memory\nC\tD")
        self.assertTrue(self.page.is_visible("#sessionWarning"))
        self.page.click("#play")
        self.assertEqual(self.page.inner_text("#definition"), "D")

    def test_voice_privacy_and_stale_boundaries(self):
        self.page.add_init_script("""
            window.spoken=[];
            window.voices=[{name:'Premium',lang:'en-US',voiceURI:'remote',localService:false}];
            Object.defineProperty(window,'speechSynthesis',{value:{
                speak:u=>spoken.push(u),cancel:()=>{},getVoices:()=>voices
            }});
            window.SpeechSynthesisUtterance=class {constructor(text){this.text=text}};
            localStorage.setItem('factDropVoice1','missing');
        """)
        self.start(controlled=True)
        self.js("playing=true;voice=1;beginRead('Test',1)")
        self.assertEqual(self.js("[read.mode,spoken.length]"), ["estimated", 0])
        self.page.click("#voiceSettings")
        self.page.check("#localOnly")
        self.page.click("#test2")
        self.assertEqual(self.js("spoken.length"), 0)
        self.page.click("#closeVoices")
        self.js("""() => {
            voices.push({name:'Local',lang:'en-US',voiceURI:'here',localService:true});
            playing=true;
            beginRead('One two three four five six seven',2);
            const current=spoken.at(-1);
            current.onstart();
            current.onboundary({charIndex:4});
            for(let i=0;i<37;i++) tickRead(.1);
        }""")
        self.assertTrue(self.js("spoken.at(-1).voice.localService"))
        self.assertGreater(self.js("read.index"), 1)
        self.js("spoken.at(-1).onboundary({charIndex:19})")
        self.assertEqual(self.js("spokenWord"), "five")
        self.js("stopRead();beginRead('New text',2);spoken.at(-2).onend()")
        self.assertFalse(self.js("read.done"))

    def test_recorded_words_pause_and_fallback(self):
        self.start(controlled=True)
        self.page.add_script_tag(content="""
            window.Audio = class {
                currentTime = 0;
                play() { return Promise.resolve(); }
                pause() {}
            };
        """)
        self.js("""() => {
            loadRecordings([{speaker:1,text:'A B',starts:[0,.5],audio:'AAAA'}]);
            playing=true;voice=1;beginRead('A B',1);
            playerAudio.currentTime=.6;tickRead(.05);
        }""")
        self.assertEqual(self.js('[read.mode,spokenWord]'), ['recorded', 'B'])
        self.js('pauseReading();resumeReading()')
        self.assertEqual(self.js('playerAudio.currentTime'), .6)
        self.js("beginRead('A B',2)")
        self.assertTrue(self.js("playerAudio===null && read.mode!=='recorded'"))
