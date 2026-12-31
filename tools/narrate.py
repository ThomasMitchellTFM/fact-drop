"""Prepare local ElevenLabs recordings. No paid requests without an explicit budget."""
import argparse
import json
import os
from pathlib import Path
import re
import sys

if __package__:
    from . import voice_cache
else:
    import voice_cache

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'narration'
MODEL = voice_cache.MODEL
DEFAULT_VOICES = ('Xb7hH8MSUJpSbSDYk0k2', 'JBFqnCBsd6RMkjVDRZzb')


def lesson_template():
    """Locate the empty JSON slot before making any paid requests."""
    html = (ROOT / 'index.html').read_text(encoding='utf8')
    slot = r'(<script type="application/json" id="embeddedLesson">)\s*null\s*(</script>)'
    parts = re.split(slot, html)
    if len(parts) != 4:
        raise ValueError('Expected exactly one empty embeddedLesson in index.html')
    return parts[0] + parts[1], parts[2] + parts[3]


def standalone(template, tsv, clips):
    # A literal </script> in teacher-provided text must not close the JSON block.
    data = json.dumps(dict(tsv=tsv, clips=clips)).replace('<', '\\u003c')
    return template[0] + data + template[1]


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


def narration_text(text):
    """Match the game's pronunciation of fill-in-the-blank prompts."""
    def blank(match):
        left = text[match.start() - 1:match.start()]
        right = text[match.end():match.end() + 1]
        return (' ' if left.isalnum() else '') + 'blank' + (' ' if right.isalnum() else '')

    return re.sub(r'_+', blank, text)


def record(voice, text):
    return voice_cache.record(voice, text, os.getenv('ELEVENLABS_API_KEY'))


def lesson_plan(tsv, voices):
    """Map each distinct synthesis request to the narrator slots that use it."""
    if not all(re.fullmatch(r'[a-zA-Z0-9_-]+', v) for v in voices):
        raise ValueError('Invalid voice ID')
    plan = {}
    for speaker, text in lines(tsv):
        pair = voices[speaker - 1], narration_text(text)
        speakers = plan.setdefault(pair, [])
        if speaker not in speakers:
            speakers.append(speaker)
    return plan


def cached_clips(cache, plan, missing=()):
    clips = []
    for (voice, text), speakers in plan.items():
        if (voice, text) in missing:
            continue
        path = voice_cache.local_path(cache, voice, text)
        clip = json.loads(path.read_bytes())
        clips.extend(dict(speaker=s, text=text, **clip) for s in speakers)
    return clips


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('lesson', type=Path, nargs='?', default=ROOT / 'datasets/short_sample.tsv')
    parser.add_argument('--voice1', '--alice', default=DEFAULT_VOICES[0])
    parser.add_argument('--voice2', '--george', default=DEFAULT_VOICES[1])
    parser.add_argument('--generate', type=int, metavar='MAX_CHARACTERS')
    parser.add_argument('--s3-bucket', help='Private shared voice cache (requires boto3)')
    args = parser.parse_args()
    shared = voice_cache.connect(args.s3_bucket) if args.s3_bucket is not None else None
    cache = OUT / 'cache'
    tsv = args.lesson.read_text(encoding='utf8')
    plan = lesson_plan(tsv, (args.voice1, args.voice2))
    requests = list(plan)
    if shared:
        missing = shared.missing(cache, requests, dry=args.generate is None)
    else:
        missing = [(v, t) for v, t in requests if not voice_cache.local_path(cache, v, t).exists()]
    pending = sum(len(t) for _, t in missing)
    print(sum(map(len, plan.values())), 'clips;', pending, 'uncached characters', flush=True)
    if args.generate is None:
        return
    if pending > args.generate:
        raise SystemExit('Over budget. No ElevenLabs requests sent.')
    template = lesson_template()
    cache.mkdir(parents=True, exist_ok=True)
    if shared and missing and not os.getenv('ELEVENLABS_API_KEY'):
        raise SystemExit('Missing ELEVENLABS_API_KEY')
    for index, (voice, text) in enumerate(missing, 1):
        if shared:
            shared.resolve(cache, voice, text, generate=lambda: record(voice, text))
        else:
            clip = record(voice, text)
            voice_cache.save(voice_cache.local_path(cache, voice, text), json.dumps(clip).encode())
        print(index, 'saved', flush=True)
    clips = cached_clips(cache, plan)
    pack = OUT / (args.lesson.stem + '.voices.json')
    pack.write_text(json.dumps(clips))
    print(pack)
    output = OUT / (args.lesson.stem + '.html')
    output.write_text(standalone(template, tsv, clips), encoding='utf8')
    print(output)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f'Could not create narration. {error}')
