import contextlib
import io
import json
import os
import re
import sys
import tempfile
import threading
import unittest
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
for part in ("shared", "tools", ".", "skills/social-results-review/scripts", "skills/social-video-script/scripts",
             "skills/social-content-calendar/scripts", "skills/social-carousel-writer/scripts", "skills/social-post-publisher/scripts"):
    sys.path.append(str(ROOT / part))
import build  # noqa: E402
import check_post as cp  # noqa: E402
import install  # noqa: E402
import make_reminders  # noqa: E402
import make_slides  # noqa: E402
import make_subtitles  # noqa: E402
import publish_post  # noqa: E402
import review_results  # noqa: E402

FAMILY = "\U0001F469\u200d\U0001F469\u200d\U0001F467"
RULES = json.loads((ROOT / "shared/platforms.json").read_text(encoding="utf-8"))["platforms"]


def run(main, *args, stdin=b""):
    out, err = io.StringIO(), io.StringIO()
    fake = mock.Mock(buffer=io.BytesIO(stdin))
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), mock.patch.object(sys, "stdin", fake):
        code = main([str(a) for a in args])
    return code, out.getvalue(), err.getvalue()


class Counting(unittest.TestCase):
    def test_x(self):
        self.assertEqual(cp.x_length("a" * 280), 280)
        self.assertEqual(cp.x_length("see https://example.com/" + "x" * 90 + "."), 4 + 23 + 1)
        self.assertEqual(cp.x_length(FAMILY), 2)
        self.assertEqual(cp.x_length("\u65e5\u672c"), 4)
        self.assertEqual(cp.x_length("e\u0301"), 1)
        self.assertEqual(cp.x_length("\u0633\u0644\u0627\u0645"), 4)

    def test_what_a_reader_sees(self):
        self.assertEqual(cp.count(FAMILY, "graphemes"), 1)
        self.assertEqual(cp.count("\U0001F1F5\U0001F1F0\U0001F1EC\U0001F1E7", "graphemes"), 2)
        self.assertEqual(cp.count("1\ufe0f\u20e3", "graphemes"), 1)
        self.assertEqual(cp.count("\U0001F44D\U0001F3FD", "graphemes"), 1)
        self.assertEqual(cp.count("a\nb", "graphemes"), 3)

    def test_other_ways(self):
        self.assertEqual(cp.count("a\nb", "utf16_newline2"), 4)
        self.assertEqual(cp.count("\U0001F600", "utf16"), 2)
        self.assertEqual(cp.count("\u0633", "utf8_bytes"), 2)
        self.assertEqual(cp.count("ok \U0001F600", "codepoints_emoji_bytes"), 7)
        self.assertEqual(cp.count("@ali@example.social hi", "mastodon"), 7)
        self.assertEqual(cp.count("https://a.example/" + "b" * 80, "mastodon"), 23)
        self.assertEqual(cp.youtube_tags_length(["one", "two words"]), 3 + 11 + 1)

    def test_link_ends(self):
        self.assertEqual(cp.urls("(https://a.example/x) https://a.example/b_(c)."), ["https://a.example/x", "https://a.example/b_(c)"])


class Limits(unittest.TestCase):
    def fits(self, key, text, **kw):
        return cp.check(key, RULES[key], text, **kw)["fits"]

    def test_edges(self):
        for key, n in (("linkedin", 3000), ("x", 280), ("threads", 500), ("bluesky", 300), ("telegram", 4096), ("instagram", 2200)):
            self.assertTrue(self.fits(key, "a" * n), key)
            self.assertFalse(self.fits(key, "a" * (n + 1)), key)

    def test_instagram_tags(self):
        self.assertTrue(self.fits("instagram", " ".join("#t%d" % i for i in range(30))))
        self.assertFalse(self.fits("instagram", " ".join("#t%d" % i for i in range(31))))
        self.assertFalse(self.fits("instagram", " ".join("@u%d" % i for i in range(21))))

    def test_threads_links(self):
        self.assertFalse(self.fits("threads", " ".join("https://a.example/%d" % i for i in range(6))))

    def test_youtube(self):
        self.assertFalse(self.fits("youtube", "text"))
        self.assertTrue(self.fits("youtube", "text", title="t" * 100))
        self.assertFalse(self.fits("youtube", "text", title="t" * 101))
        self.assertFalse(self.fits("youtube", "a < b", title="t"))
        self.assertFalse(self.fits("youtube", "\u0633" * 2501, title="t"))

    def test_leftovers(self):
        for bad in ("Hi [your name]", "Call {{phone}}", "TODO price", "Lorem ipsum", ""):
            self.assertFalse(self.fits("linkedin", bad), bad)
        for good in ("[Updated] We open at nine.", "Read #1 in the list", "Size XL"):
            self.assertTrue(self.fits("linkedin", good), good)

    def test_command(self):
        self.assertEqual(run(cp.main, "x", "-", stdin=b"hello")[0], 0)
        self.assertEqual(run(cp.main, "x", "-", stdin=b"h" * 281)[0], 1)
        self.assertEqual(run(cp.main, "nowhere", "-", stdin=b"hello")[0], 2)
        self.assertEqual(run(cp.main, "x", "/no/such/file")[0], 2)
        self.assertEqual(run(cp.main, "mastodon", "-", "--limit", "900", stdin=b"h" * 900)[0], 0)
        self.assertEqual(run(cp.main, "--list")[0], 0)

    def test_data(self):
        for key, r in RULES.items():
            self.assertTrue(r["source"].startswith("https://"), key)
            self.assertIn(r["basis"], ("official", "secondary"), key)
            cp.count("x", r["count"])


class Threads(unittest.TestCase):
    def test_split(self):
        text = "\n\n".join("Sentence number %d says one thing. It then says another thing about it." % i for i in range(40))
        parts = cp.split_thread(text, "x_weighted", 280)
        self.assertTrue(all(cp.x_length(p) <= 280 for p in parts))
        self.assertTrue(parts[-1].endswith(" {0}/{0}".format(len(parts))))
        joined = " ".join(re.sub(r" \d+/\d+$", "", p) for p in parts)
        self.assertEqual(joined.split(), text.split())

    def test_short_and_impossible(self):
        self.assertEqual(cp.split_thread("Short.", "x_weighted", 280), ["Short."])
        with self.assertRaises(ValueError):
            cp.split_thread("a" * 600, "x_weighted", 280)


class Tools(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dir = Path(d.name).resolve()

    def test_numbers(self):
        for s, n in (("1,234", 1234), ("1.234", 1234), ("12.5", 12.5), ("3.4K", 3400), ("5%", 5), ("1.234,5", 1234.5), ("", None), ("n/a", None)):
            self.assertEqual(review_results.number(s), n, s)

    def test_results(self):
        f = self.dir / "e.csv"
        f.write_text("Date,Caption,Views,Format\n" + "".join("2026-12-%02d,Post %d,%d,%s\n" % (i, i, i * 100, "video" if i % 2 else "photo") for i in range(1, 12)), encoding="utf-8")
        code, out, _ = run(review_results.main, f, "--by", "format")
        self.assertEqual(code, 0)
        self.assertIn("Median: 600", out)
        self.assertIn("6 posts", out)
        self.assertEqual(run(review_results.main, f, "--metric", "saves")[0], 2)
        self.assertIn("Tuesday", run(review_results.main, f, "--by", "weekday")[1])

    def test_subtitles(self):
        made = make_subtitles.srt("One short line here. Then a second sentence, with a pause.", seconds=10)
        times = re.findall(r"(\d\d:\d\d:\d\d,\d{3}) --> (\d\d:\d\d:\d\d,\d{3})", made)
        self.assertEqual(times[0][0], "00:00:00,000")
        self.assertEqual(times[-1][1], "00:00:10,000")
        self.assertTrue(all(a[1] == b[0] for a, b in zip(times, times[1:])))

    def test_reminders(self):
        plan = ("| Date | Time and zone | Platform | Subject | Job | Material needed, and from whom | Status |\n|---|---|---|---|---|---|---|\n"
                "| 2027-01-31 | 18:30 | LinkedIn | New price list, simple | news | photo from Ali | approved |\n"
                "| 2027-02-01 | 6:05 pm | X | Second | help | - | draft |\n"
                "| soon | 18:30 | X | Someday | help | - | draft |\n"
                "| 2027-02-02 | 09:00 | X | Old | help | - | published |\n")
        zone = timezone(timedelta(hours=5))
        made, n, skipped = make_reminders.build(plan, zone, 10, datetime(2027, 1, 1, tzinfo=timezone.utc))
        self.assertEqual((n, skipped), (2, ["X: Someday"]))
        self.assertIn("DTSTART:20270131T133000Z", made)
        self.assertIn("DTSTART:20270201T130500Z", made)
        self.assertIn("New price list\\, simple", made)
        self.assertTrue(all(len(x.encode()) <= 75 for x in made.split("\r\n")))
        f = self.dir / "calendar.md"
        f.write_text(plan, encoding="utf-8")
        out = self.dir / "r.ics"
        self.assertEqual(run(make_reminders.main, f, "--zone", "+05:00", "-o", out)[0], 0)
        self.assertIn(b"DTSTART:20270131T133000Z", out.read_bytes())
        code, _, err = run(make_reminders.main, f, "--zone", "No/Where", "-o", out)
        self.assertEqual(code, 2)
        self.assertIn("+05:00", err)

    def test_slides(self):
        (self.dir / "p.png").write_bytes(b"\x89PNG")
        text = "# Cover <b>\n---\n## \u0633\u0644\u0627\u0645\n\u06cc\u06c1 \u0627\u06cc\u06a9 \u0645\u062b\u0627\u0644 \u06c1\u06d2\n---\n## Two\n- **a**\n- b\n![A cat](p.png)\n> Source: us\n"
        made, n = make_slides.page(text, "Me & you", "portrait", "#ffffff", "#111111", "#ffee00", self.dir)
        self.assertEqual(n, 3)
        self.assertIn("Cover &lt;b&gt;", made)
        self.assertEqual(made.count('dir="rtl"'), 1)
        self.assertIn('alt="A cat"', made)
        self.assertIn('<p class="n">Source: us</p>', made)
        self.assertIn(".f{background:#ffee00;color:#111111}", made)
        with self.assertRaises(ValueError):
            make_slides.page("![x](../secret.png)", "", "portrait", "#ffffff", "#111111", "#000000", self.dir)
        f = self.dir / "s.md"
        f.write_text(text, encoding="utf-8")
        self.assertEqual(run(make_slides.main, f, "-o", self.dir / "s.html", "--ink", "#dddddd")[0], 2)

    def test_install(self):
        to = self.dir / "there"
        self.assertEqual(run(install.main, "--to", to)[0], 0)
        self.assertEqual(len(list(to.iterdir())), len(build.NEEDS))
        mine = to / "social-post-writer" / "SKILL.md"
        mine.write_text("changed", encoding="utf-8")
        self.assertEqual(run(install.main, "--to", to)[0], 1)
        self.assertEqual(mine.read_text(encoding="utf-8"), "changed")
        self.assertEqual(run(install.main, "--to", to, "--update")[0], 0)
        self.assertNotEqual(mine.read_text(encoding="utf-8"), "changed")
        (to / "someone-else").mkdir()
        self.assertEqual(run(install.main, "--to", to, "--remove")[0], 0)
        self.assertEqual([p.name for p in to.iterdir()], ["someone-else"])


class StandIn(BaseHTTPRequestHandler):
    """Answers like the networks do, so nothing real is contacted."""
    seen, fail = [], None

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        StandIn.seen.append((self.path, dict(self.headers), body))
        code, answer = 200, {}
        if self.path.endswith("createSession"):
            answer = {"accessJwt": "jwt", "did": "did:plc:me", "handle": "me.example"}
        elif self.path.endswith("uploadBlob"):
            answer = {"blob": {"ref": "b"}}
        elif self.path.endswith("createRecord"):
            answer = {"uri": "at://did:plc:me/app.bsky.feed.post/abc"}
        elif self.path.endswith("/media"):
            answer = {"id": "7"}
        elif self.path.endswith("/statuses"):
            answer = {"url": "https://m.example/@me/1"}
        elif "/sendMessage" in self.path or "/sendPhoto" in self.path:
            answer = {"result": {"message_id": 5}}
        if StandIn.fail and StandIn.fail[0] in self.path:
            code, answer = StandIn.fail[1], {"error": "no"}
        self.send_response(code)
        if code == 302:
            self.send_header("Location", "http://127.0.0.1:1/stolen")
        self.end_headers()
        self.wfile.write(json.dumps(answer).encode())

    def log_message(self, *args):
        pass


class Publishing(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(d.name)
        server = HTTPServer(("127.0.0.1", 0), StandIn)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        here = "http://127.0.0.1:%d" % server.server_port
        env = {"BLUESKY_SERVER": here, "BLUESKY_HANDLE": "me.example", "BLUESKY_APP_PASSWORD": "pw-secret", "MASTODON_SERVER": here,
               "MASTODON_TOKEN": "tok-secret", "TELEGRAM_API": here, "TELEGRAM_BOT_TOKEN": "bot-secret", "TELEGRAM_CHAT": "@news"}
        p = mock.patch.dict(os.environ, env)
        p.start()
        self.addCleanup(p.stop)
        StandIn.seen, StandIn.fail = [], None
        Path("p.txt").write_text("Gr\u00fc\u00dfe! Read https://a.example/x. #news", encoding="utf-8")
        Path("p.png").write_bytes(b"\x89PNG-data")

    def code(self, *args):
        c, out, err = run(publish_post.main, *args)
        self.assertEqual(c, 0, err)
        self.assertEqual(StandIn.seen, [])
        return re.search(r"--send (\w+)", out).group(1)

    def test_bluesky(self):
        args = ("bluesky", "p.txt", "--image", "p.png", "--alt", "A door")
        c, out, _ = run(publish_post.main, *args, "--send", self.code(*args))
        self.assertEqual((c, out.splitlines()[-1]), (0, "Published: https://bsky.app/profile/me.example/post/abc"))
        record = json.loads(StandIn.seen[-1][2])["record"]
        raw = record["text"].encode()
        marked = [raw[f["index"]["byteStart"]:f["index"]["byteEnd"]].decode() for f in record["facets"]]
        self.assertEqual(marked, ["https://a.example/x", "#news"])
        self.assertEqual(record["embed"]["images"][0]["alt"], "A door")
        self.assertEqual(run(publish_post.main, *args)[0], 1)  # the same post twice

    def test_mastodon_later(self):
        args = ("mastodon", "p.txt", "--at", "2099-01-31T18:30:00+05:00")
        self.assertEqual(run(publish_post.main, *args, "--send", self.code(*args))[0], 0)
        path, headers, body = StandIn.seen[-1]
        self.assertEqual(json.loads(body)["scheduled_at"], "2099-01-31T13:30:00Z")
        self.assertTrue(headers.get("Idempotency-Key"))

    def test_telegram(self):
        args = ("telegram", "p.txt", "--image", "p.png")
        c, out, err = run(publish_post.main, *args, "--send", self.code(*args))
        self.assertIn("https://t.me/news/5", out)
        self.assertIn(b"PNG-data", StandIn.seen[-1][2])
        self.assertNotIn("bot-secret", out + err)

    def test_changed_text_needs_a_new_yes(self):
        code = self.code("mastodon", "p.txt")
        Path("p.txt").write_text("Something else", encoding="utf-8")
        self.assertEqual(run(publish_post.main, "mastodon", "p.txt", "--send", code)[0], 1)
        self.assertEqual(StandIn.seen, [])

    def test_unclear_is_not_repeated(self):
        code = self.code("mastodon", "p.txt")
        StandIn.fail = ("/statuses", 502)
        self.assertEqual(run(publish_post.main, "mastodon", "p.txt", "--send", code)[0], 3)
        StandIn.fail = None
        self.assertEqual(run(publish_post.main, "mastodon", "p.txt", "--send", code)[0], 1)
        self.assertEqual(len(StandIn.seen), 1)

    def test_refused_can_be_tried_again(self):
        code = self.code("mastodon", "p.txt")
        StandIn.fail = ("/statuses", 422)
        self.assertEqual(run(publish_post.main, "mastodon", "p.txt", "--send", code)[0], 1)
        StandIn.fail = None
        self.assertEqual(run(publish_post.main, "mastodon", "p.txt", "--send", code)[0], 0)

    def test_key_does_not_follow_a_redirect(self):
        code = self.code("telegram", "p.txt")
        StandIn.fail = ("/sendMessage", 302)
        c, out, err = run(publish_post.main, "telegram", "p.txt", "--send", code)
        self.assertEqual(c, 1)
        self.assertNotIn("bot-secret", out + err)

    def test_no_connection_hides_the_key(self):
        code_env = {"TELEGRAM_API": "http://127.0.0.1:1"}
        with mock.patch.dict(os.environ, code_env):
            code = self.code("telegram", "p.txt")
            c, out, err = run(publish_post.main, "telegram", "p.txt", "--send", code)
        self.assertEqual(c, 3)
        self.assertNotIn("bot-secret", out + err)

    def test_links_and_missing_keys(self):
        c, out, _ = run(publish_post.main, "x", "p.txt")
        self.assertIn("https://x.com/intent/post?text=Gr%C3%BC", out)
        self.assertEqual(run(publish_post.main, "x", "p.txt", "--send", "abc")[0], 2)
        with mock.patch.dict(os.environ, {"MASTODON_TOKEN": ""}):
            self.assertIn("MASTODON_TOKEN", run(publish_post.main, "mastodon", "p.txt")[2])
        with mock.patch.dict(os.environ, {"MASTODON_SERVER": "http://m.example"}):
            code = self.code("mastodon", "p.txt")
            self.assertEqual(run(publish_post.main, "mastodon", "p.txt", "--send", code)[0], 1)


class Kit(unittest.TestCase):
    def test_skills(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(build.problems(), [])
        for skill, names in build.NEEDS.items():
            for f in names:
                copy = ROOT / "skills" / skill / ("references" if f.endswith(".md") else "scripts") / f
                self.assertEqual(copy.read_bytes(), (ROOT / "shared" / f).read_bytes(), str(copy))
        del out


if __name__ == "__main__":
    unittest.main()
