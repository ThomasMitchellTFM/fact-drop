"""Prepare local ElevenLabs recordings. No paid requests without an explicit budget."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import urllib.request
import urllib.error

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'narration'
MODEL = 'eleven_multilingual_v2'


def lines(tsv):
    rows = [line for line in tsv.lstrip('\ufeff').splitlines() if line.strip()]
    if not 2 <= len(rows) <= 41 or '\t' in rows[0].strip():
        raise ValueError('Expected a title and 1–40 facts')
    for row in rows[1:]:
        cells = [c.strip() for c in row.split('\t')]
        term, definition, *extra = cells
        if not term or not definition:
            raise ValueError('Missing term or definition')
        if extra and extra[0].lower() == '@branch':
            marker, scenario, a, b, preferred, t1, o1, t2, o2, end, *extra = extra
            if preferred.lower() not in ('1', '2', 'both') or not all(cells[3:12]):
                raise ValueError('Invalid branch')
            yield from [(2, scenario), (1, a), (2, b), (2, t1), (1, o1),
                        (1, t1 if t2 == '=' else t2), (2, o1 if o2 == '=' else o2),
                        (1, end), (2, end)]
        yield from [(2, definition), (2, term)]
        for i, text in enumerate(extra):
            if text:
                yield i % 2 + 1, text


def record(voice, text):
    key = os.getenv('ELEVENLABS_API_KEY')
    if not key:
        raise SystemExit('Missing ELEVENLABS_API_KEY')
    if not re.fullmatch('[a-zA-Z0-9_-]+', voice):
        raise ValueError('Invalid voice ID')
    req = urllib.request.Request(
        f'https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps',
        data=json.dumps(dict(text=text, model_id=MODEL)).encode(),
        headers={'xi-api-key': key, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.load(response)
    except urllib.error.HTTPError as error:
        detail = json.loads(error.read()).get('detail', {})
        raise SystemExit(f'ElevenLabs HTTP {error.code}: {detail.get("status","unknown")}')
    alignment = result['alignment']
    if ''.join(alignment['characters']) != text:
        raise ValueError('Unexpected alignment text')
    times = alignment['character_start_times_seconds']
    audio = result['audio_base64']
    if not base64.b64decode(audio, validate=True):
        raise ValueError('Empty audio')
    return dict(audio=audio, starts=[times[m.start()] for m in re.finditer(r'\S+', text)])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('lesson', type=Path, nargs='?', default=ROOT/'datasets/short_sample.tsv')
    parser.add_argument('--alice', '--voice1', default='Xb7hH8MSUJpSbSDYk0k2')
    parser.add_argument('--george', '--voice2', default='JBFqnCBsd6RMkjVDRZzb')
    parser.add_argument('--generate', type=int, metavar='MAX_CHARACTERS')
    args = parser.parse_args()
    cache = OUT / 'cache'
    plan = {}
    for speaker, text in lines(args.lesson.read_text(encoding='utf8')):
        text = re.sub(r'_+', lambda m: (' ' if m.start() and text[m.start()-1].isalnum() else '')
                      + 'blank' + (' ' if text[m.end():m.end()+1].isalnum() else ''), text)
        voice = (args.alice, args.george)[speaker-1]
        digest = hashlib.sha256(json.dumps([MODEL, voice, text]).encode()).hexdigest()
        plan[speaker, text] = voice, cache / (digest + '.json')
    pending = sum(len(t) for (_, t), (_, f) in plan.items() if not f.exists())
    print(len(plan), 'clips;', pending, 'uncached characters', flush=True)
    if args.generate is None:
        return
    if pending > args.generate:
        raise SystemExit('Over budget. No requests sent.')
    cache.mkdir(parents=True, exist_ok=True)
    clips = []
    for (speaker, text), (voice, path) in plan.items():
        if not path.exists():
            clip = record(voice, text)
            tmp = path.with_suffix('.tmp')
            tmp.write_text(json.dumps(clip))
            tmp.replace(path)
            print(len(clips)+1, 'saved', flush=True)
        clips.append(dict(speaker=speaker, text=text, **json.loads(path.read_text())))
    pack = OUT / (args.lesson.stem + '.voices.json')
    pack.write_text(json.dumps(clips))
    print(pack)
    # Escape markup even for teacher-provided text inside the inline script.
    template = (ROOT / 'index.html').read_text(encoding='utf8')
    data = json.dumps(clips).replace('<', '\\u003c')
    lesson = json.dumps(args.lesson.read_text(encoding='utf8')).replace('<', '\\u003c')
    html = template.replace('id="embeddedPack">[]', 'id="embeddedPack">' + data)
    html = html.replace("source = localStorage.getItem('factDropTSV') || SAMPLE;",
                        "source = " + lesson + ";")
    output = OUT / (args.lesson.stem + '.html')
    output.write_text(html, encoding='utf8')
    print(output)


if __name__ == '__main__':
    main()
