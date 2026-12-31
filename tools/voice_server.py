"""Serve Fact Drop on loopback with a private S3 narration cache."""

import argparse
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import secrets
import sys
from threading import Lock

if __package__:
    from . import narrate, voice_cache
else:
    import narrate
    import voice_cache


class Session:
    def __init__(self, shared, cache, voices, limit):
        self.shared, self.cache, self.voices = shared, cache, voices
        self.remaining = limit
        self.pending = {}
        self.lock = Lock()

    def sync(self, tsv):
        self.pending.clear()
        if not isinstance(tsv, str):
            raise ValueError("Expected lesson text.")
        plan = narrate.lesson_plan(tsv, self.voices)
        if len(plan) > 1000 or any(len(text) > 10000 for _, text in plan):
            raise ValueError("Use up to 1,000 lines of at most 10,000 characters each.")
        missing = self.shared.missing(self.cache, list(plan), dry=False)
        clips = narrate.cached_clips(self.cache, plan, set(missing))
        characters = sum(len(text) for _, text in missing)
        if characters <= self.remaining:
            for pair in missing:
                self.pending[secrets.token_urlsafe()] = (*pair, plan[pair])
        return dict(clips=clips, missing=len(missing), characters=characters,
                    tickets=list(self.pending), remaining=self.remaining)

    def generate(self, ticket):
        # Only the last checked lesson can incur charges, once per requested line.
        if not isinstance(ticket, str) or ticket not in self.pending:
            raise ValueError("Sync the current lesson again before generating.")
        voice, text, speakers = self.pending.pop(ticket)
        if len(text) > self.remaining:
            raise ValueError("Character limit reached.")

        def spend():
            # Count attempted calls even if the provider response is lost.
            self.remaining -= len(text)
            return narrate.record(voice, text)

        clip = self.shared.resolve(self.cache, voice, text, generate=spend)
        return dict(clips=[dict(speaker=s, text=text, **clip) for s in speakers])


class Game(BaseHTTPRequestHandler):
    def reply(self, data, status=200):
        html = isinstance(data, bytes)
        body = data if html else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8" if html else "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass  # The teacher closed settings while the current clip was finishing.

    def do_GET(self):
        if self.headers.get("Host") != self.server.host or self.path not in ("/", "/index.html"):
            return self.send_error(404)
        html = (narrate.ROOT / "index.html").read_bytes()
        self.reply(html.replace(b'id="sharedVoices" hidden', b'id="sharedVoices"'))

    def do_POST(self):
        host = self.server.host
        if (self.headers.get("Host") != host or self.headers.get("Origin") != "http://" + host
                or self.headers.get_content_type() != "application/json"):
            return self.send_error(403)
        if self.path not in ("/sync", "/record"):
            return self.send_error(404)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 512 * 1024:
                return self.reply({"error": "Use a smaller lesson."}, 413)
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                return self.send_error(400)
            session = self.server.session
            with session.lock:
                if self.path == "/sync":
                    result = session.sync(data.get("tsv"))
                else:
                    result = session.generate(data.get("ticket"))
        except (ValueError, OSError, KeyError, http.client.HTTPException) as error:
            message = str(error) if type(error) is ValueError else "Check your connection and recordings."
            return self.reply({"error": message}, 502)
        self.reply(result)


def serve(session, port=8766):
    server = ThreadingHTTPServer(("127.0.0.1", port), Game)
    server.host = "127.0.0.1:" + str(server.server_port)
    server.session = session
    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--s3-bucket", default=os.getenv("VOICE_BUCKET"))
    parser.add_argument("--voice1", default=narrate.DEFAULT_VOICES[0])
    parser.add_argument("--voice2", default=narrate.DEFAULT_VOICES[1])
    parser.add_argument("--max-characters", type=int, default=0, help="Session limit for new speech (default 0)")
    args = parser.parse_args()
    if not args.s3_bucket:
        parser.error("Set VOICE_BUCKET or supply --s3-bucket.")
    if args.max_characters < 0:
        parser.error("Use a nonnegative character limit.")
    if args.max_characters and not os.getenv("ELEVENLABS_API_KEY"):
        parser.error("Generating new speech requires ELEVENLABS_API_KEY.")
    session = Session(voice_cache.connect(args.s3_bucket), narrate.OUT / "cache",
                      (args.voice1, args.voice2), args.max_characters)
    with serve(session) as server:
        print(f"Open http://{server.host}/ and choose Settings → Voices. "
              f"New speech limit: {session.remaining} characters. Ctrl+C stops the server.", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError) as error:
        sys.exit(str(error))
