import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from datetime import date, datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
for part in ("shared", "tools", "trials", ".",
             "skills/social-content-calendar/scripts", "skills/social-carousel-writer/scripts", "skills/social-post-publisher/scripts",
             "skills/social-video-maker/scripts", "skills/social-conversation-tracker/scripts", "skills/social-audience-review/scripts"):
    sys.path.append(str(ROOT / part))
import build  # noqa: E402
import check_post as cp  # noqa: E402
import followups  # noqa: E402
import install  # noqa: E402
import make_reminders  # noqa: E402
import make_slides  # noqa: E402
import make_subtitles  # noqa: E402
import publish_post  # noqa: E402
import read_public  # noqa: E402
import read_table  # noqa: E402
import review_results  # noqa: E402
import style_check  # noqa: E402
import try_skills  # noqa: E402
import video_kit  # noqa: E402
import who_engaged  # noqa: E402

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
        self.assertTrue(self.fits("instagram", " ".join("#t%d" % i for i in range(5))))
        self.assertFalse(self.fits("instagram", " ".join("#t%d" % i for i in range(6))))
        self.assertFalse(self.fits("instagram", " ".join("@u%d" % i for i in range(21))))

    def test_threads_links(self):
        self.assertFalse(self.fits("threads", " ".join("https://a.example/%d" % i for i in range(6))))

    def test_youtube(self):
        self.assertFalse(self.fits("youtube", "text"))
        self.assertTrue(self.fits("youtube", "text", title="t" * 100))
        self.assertFalse(self.fits("youtube", "text", title="t" * 101))
        self.assertFalse(self.fits("youtube", "a < b", title="t"))
        # Characters count, not bytes: Urdu and Hindi texts get the same room as English ones.
        self.assertTrue(self.fits("youtube", "\u0633" * 5000, title="t"))
        self.assertFalse(self.fits("youtube", "\u0633" * 5001, title="t"))

    def test_links_without_https(self):
        self.assertEqual(cp.x_length("example.com"), 23)
        self.assertEqual(cp.x_length("See www.shop.co.uk/a?b=1 now"), 4 + 23 + 4)
        for no_link in ("me@example.com", "e.g. this", "Node.js", "3.5 kg", "@name.com"):
            self.assertEqual(cp.x_length(no_link), len(no_link), no_link)
        self.assertEqual(cp.urls("\u062f\u06cc\u06a9\u06be\u06cc\u06ba https://a.example/x\u06d4"), ["https://a.example/x"])

    def test_hashtags_with_vowel_signs(self):
        self.assertEqual(cp.HASHTAG.findall("#\u0939\u093f\u0928\u094d\u0926\u0940, #news #1"), ["\u0939\u093f\u0928\u094d\u0926\u0940", "news"])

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
        self.assertEqual(run(cp.main, "x", "-", "--limit", "25000", stdin=b"h" * 900)[0], 0)
        self.assertEqual(run(cp.main, "linkedin", "-", "--limit", "900", stdin=b"h")[0], 2)
        self.assertEqual(run(cp.main, "x", "-", stdin="Saved by Windows".encode("utf-16"))[0], 0)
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

    def test_lists_stay_lists(self):
        text = "Start.\n\n" + "\n".join("%d. Do the thing number %d with care and patience today" % (i, i) for i in range(1, 9))
        for part in cp.split_thread(text, "x_weighted", 280):
            self.assertNotRegex(part, r"(?m)(^| )\d\.( \d/\d)?$")
            self.assertNotRegex(part, r"today \d\.")
        self.assertEqual(cp.split_sentences("1. Do it. Dr. Khan came at 5 p.m. on Friday. In 2026. Then"), ["1. Do it.", "Dr. Khan came at 5 p.m. on Friday.", "In 2026.", "Then"])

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
        for column, wanted in ((["1,234", "56", "7,001,000"], [1234, 56, 7001000]), (["1.234", "56"], [1234, 56]), (["1.234,5", "2"], [1234.5, 2]),
                               (["1,234.5", "3.4K", "", "n/a"], [1234.5, 3400, None, None]), (["0.045", "3.125", "2.5"], [.045, 3.125, 2.5]),
                               (["0,045", "3,125"], [.045, 3.125]), (["5%", "3.125%"], [5, 3.125]), (["3,4K", "\u20ac12"], [3400, 12]), (["-5"], [-5])):
            self.assertEqual(read_table.numbers(column), wanted, column)

    def test_dates(self):
        def days(*column):
            got, sure = read_table.dates(column)
            return [d and d.date().isoformat() for d in got], sure

        self.assertEqual(days("12/25/2026", "01/02/2027"), (["2026-12-25", "2027-01-02"], True))
        self.assertEqual(days("25/12/2026 10:00", "01/02/2027"), (["2026-12-25", "2027-02-01"], True))
        self.assertEqual(days("03/04/2026"), ([None], False))
        self.assertEqual(days("03.04.2026", "2026-12-01T10:00", "Dec 5, 2026", "5 Dec 2026", "Sat, 5 Dec 2026", "soon"),
                         (["2026-04-03", "2026-12-01", "2026-12-05", "2026-12-05", "2026-12-05", None], True))

    def test_tables_as_people_have_them(self):
        f = self.dir / "t.csv"
        for raw in (b"Post analytics, my page\nPost title,Created date,Impressions\n\"Hi, you\",12/25/2026,500\n",
                    b"Post title;Created date;Impressions\n\"Hi, you\";12/25/2026;500\n",
                    "Post title\tCreated date\tImpressions\nHi, you\t12/25/2026\t500\n".encode("utf-16"),
                    b"\xef\xbb\xbfPost title,Created date,Impressions\r\n\"Hi, you\",12/25/2026,500\r\n"):
            f.write_bytes(raw)
            head, rows = read_table.read_table(f, review_results.METRICS + review_results.LABELS + review_results.DATES)
            self.assertEqual(rows, [{"Post title": "Hi, you", "Created date": "12/25/2026", "Impressions": "500"}], raw)
            self.assertIn("Friday", run(review_results.main, f, "--by", "weekday")[1])
        f.write_bytes("text,likes\nCaf\u00e9,5\n".encode("cp1252"))
        self.assertIn("Caf\u00e9", str(read_table.read_table(f, ["likes"])[1]))
        f.write_bytes(b"")
        self.assertEqual(run(review_results.main, f)[0], 2)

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

    def test_subtitle_file(self):
        (self.dir / "s.txt").write_text("Dr. Khan is here. 1 of 2.", encoding="utf-8")
        self.assertEqual(run(make_subtitles.main, self.dir / "s.txt", "--seconds", "4", "-o", self.dir / "s.srt")[0], 0)
        made = (self.dir / "s.srt").read_bytes()
        self.assertIn(b"\nDr. Khan is here.\n", made)
        self.assertNotIn(b"\r", made)

    def test_reminder_times(self):
        plan = ("| Date and time | Network | Post in one sentence | Status |\n|---|---|---|---|\n| 2027-01-31 6:30 p.m. | X | Same | draft |\n"
                "| 2027-01-31 08:00 | X | Same | draft |\n| 2027-02-01 08:00 | X | Out | Published 1 Feb |\n")
        made, n, skipped = make_reminders.build(plan, timezone.utc, 10, datetime(2027, 1, 1, tzinfo=timezone.utc))
        self.assertEqual((n, skipped), (2, []))
        self.assertIn("DTSTART:20270131T183000Z", made)
        self.assertEqual(len(set(re.findall("UID:(.+)", made))), 2)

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

    def test_slides_keep_the_source(self):
        f = self.dir / "s.md"
        f.write_text("# One\n# Two", encoding="utf-8")
        self.assertEqual(run(make_slides.main, f, "-o", f)[0], 2)
        self.assertEqual(f.read_text(encoding="utf-8"), "# One\n# Two")
        self.assertEqual(run(make_slides.main, f, "-o", self.dir / "s.html")[0], 0)
        self.assertIn("<h1>One</h1><p><b>Two</b></p>", (self.dir / "s.html").read_text(encoding="utf-8"))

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

    def do_GET(self):
        known = self.path.endswith("resolveHandle?handle=friend.example")
        self.send_response(200 if known else 400)
        self.end_headers()
        self.wfile.write(b'{"did": "did:plc:friend"}' if known else b"{}")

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

    def test_bluesky_names(self):
        Path("p.txt").write_text("Gr\u00fc\u00dfe @friend.example and @nobody.example", encoding="utf-8")
        self.assertEqual(run(publish_post.main, "bluesky", "p.txt", "--send", self.code("bluesky", "p.txt"))[0], 0)
        marks = json.loads(StandIn.seen[-1][2])["record"]["facets"]
        self.assertEqual([(m["index"], m["features"][0]["did"]) for m in marks], [({"byteStart": 8, "byteEnd": 23}, "did:plc:friend")])

    def test_not_from_inside_the_skill(self):
        os.chdir(Path(publish_post.__file__).resolve().parent)
        code, _, err = run(publish_post.main, "telegram", ROOT / "README.md", "--limit", "5")
        self.assertEqual(code, 2)
        code, _, err = run(publish_post.main, "telegram", ROOT / "LICENSE")
        self.assertIn("project folder", err)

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


class Style(unittest.TestCase):
    MINE = ("A client called me on Friday because his shop took nine seconds to open. I looked at the photos first. They came straight "
            "from his camera, and nobody had told him that matters. We made them smaller, and that was most of it.",
            "I get asked about hosting a lot. My answer is boring. Check your pictures and your plugins before you pay for a bigger server. "
            "Most of the time the server is fine, and if it still feels slow after that, we talk.")
    ROBOT = ("In today's fast-paced digital world, speed is crucial. It's not just about rankings, it's about trust.\n\nHere's the thing: slow "
             "shops lose.\n\nThe result? More sales.\n\nFast. Simple. Effective.\n\nWe leverage caching, images, and code. You get speed, "
             "trust, and growth.\n\nThoughts?")

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dir = Path(d.name)
        (self.dir / "voice").mkdir()
        for i, text in enumerate(self.MINE):
            (self.dir / "voice" / "{}.txt".format(i)).write_text(text, encoding="utf-8")

    def test_patterns(self):
        self.assertGreaterEqual(len(style_check.patterns(self.ROBOT)), 8)
        for text in self.MINE:
            self.assertEqual(style_check.patterns(text), [])

    def test_check_and_learn(self):
        f = self.dir / "d.txt"
        f.write_text(self.ROBOT, encoding="utf-8")
        code, out, _ = run(style_check.main, "check", f, "--voice", self.dir / "voice")
        self.assertEqual(code, 0)
        self.assertIn("differs: words per sentence", out)
        f.write_text(self.MINE[0], encoding="utf-8")
        self.assertIn("0 differences, 0 patterns", run(style_check.main, "check", f, "--voice", self.dir / "voice")[1])
        self.assertIn("Only general patterns", run(style_check.main, "check", f, "--voice", self.dir / "none")[1])
        self.assertIn("That is little", run(style_check.main, "learn", self.dir / "voice")[1])
        (self.dir / "empty").mkdir()
        self.assertEqual(run(style_check.main, "learn", self.dir / "empty")[0], 2)

    def test_facts(self):
        old = 'Load time went from 9 to 3 seconds for Ali. It does not need new hosting. See https://a.example/x and @ali_shop.'
        self.assertEqual(style_check.compare_facts(old, "Ali's shop went from 9 to 3 seconds. New hosting is not needed. @ali_shop, https://a.example/x"), ([], []))
        lost, added = style_check.compare_facts(old, "Load time went from 9 to 2 seconds for Sara. It needs new hosting.")
        self.assertIn(("number", "3 seconds"), lost)
        self.assertIn(("word for no", "not"), lost)
        self.assertIn(("link", "https://a.example/x"), lost)
        self.assertIn(("number", "2 seconds"), added)
        self.assertIn(("name", "Sara"), added)
        for a, b in (("It cost 1,200 dollars.", "It cost 1200 dollars."), ("It is 20 percent.", "It is 20%."), ("Growing is hard.", "It is hard to grow.")):
            self.assertEqual(style_check.compare_facts(a, b), ([], []), a)

    def test_small_changes_that_matter(self):
        for a, b in (("Sara called us.", "Nadia called us."), ("It cost $500.", "It cost \u20ac500."), ("3K people came.", "3M people came."), ("Three paid.", "Four paid."),
                     ("Sales grew 2 million.", "Sales grew 2 billion."), ("Ready in 5 days.", "Ready in 5 weeks."), ("nine seconds", "nine minutes"), ("version v1.2.3", "version v1.2.4"),
                     ("\u06cc\u06c1 \u0646\u06c1\u06cc\u06ba \u06c1\u06d2", "\u06cc\u06c1 \u06c1\u06d2")):
            lost, added = style_check.compare_facts(a, b)
            self.assertTrue(lost, a)

    def test_edits(self):
        got = style_check.edits("We are excited to share news. The shop opens at nine. Come early.", "The shop opens at ten. Come early.")
        self.assertEqual((got["kept"], got["cut"]), (1, ["We are excited to share news."]))
        self.assertEqual(got["changed"], [("The shop opens at nine.", "The shop opens at ten.")])

    def test_other_scripts(self):
        self.assertEqual(len(style_check.WORD.findall("\u0939\u093f\u0928\u094d\u0926\u0940 \u092e\u0947\u0902 \u0932\u093f\u0916\u0928\u093e")), 3)
        self.assertEqual(style_check.sentences("See https://a.example/x. Then \u201cDr. Khan\u201d left."), ["See link.", "Then \u201cDr. Khan\u201d left."])
        self.assertEqual(style_check.measure("\u06cc\u06c1 \u0627\u06cc\u06a9 \u0628\u0627\u062a \u06c1\u06d2\u06d4 \u062f\u0648\u0633\u0631\u06cc \u0628\u0627\u062a\u06d4")[0]["sentence"], 3)


class People(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dir = Path(d.name)

    def test_followups(self):
        f, day = self.dir / "c.csv", date(2027, 1, 10)

        def go(*args, on=day):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                return followups.main(["--file", str(f)] + list(args), today=on), out.getvalue() + err.getvalue()

        add = ("add", "--who", "Sara", "--where", "https://a.example/1", "--about", "price")
        self.assertEqual(go(*add)[0], 0)
        self.assertEqual(go(*add)[0], 2)
        self.assertIn("0 due, 1 waiting", go("due")[1])
        self.assertIn("1 due, 0 waiting", go("due", on=date(2027, 1, 12))[1])
        # Somebody who keeps answering stays on the list.
        for _ in range(3):
            self.assertIn("open, look again on 2027-01-17", go("answered", "1", on=date(2027, 1, 12))[1])
        self.assertIn("first follow-up", go("due", on=date(2027, 1, 17))[1])
        self.assertIn("open", go("nudged", "1", on=date(2027, 1, 17))[1])
        self.assertIn("last try", go("due", on=date(2027, 1, 22))[1])
        # A spreadsheet saved the list with its own separator and dates.
        f.write_text(f.read_text(encoding="utf-8").replace(",", ";").replace("2027-01-22", "22/01/2027").replace("2027-01-17", "17/01/2027"), encoding="utf-8")
        self.assertIn("last try", go("due", on=date(2027, 1, 22))[1])
        self.assertIn("closed", go("nudged", "1", on=date(2027, 1, 22))[1])
        self.assertIn("0 due, 0 waiting", go("due", on=date(2027, 3, 1))[1])
        self.assertEqual(go("close", "9")[0], 2)
        self.assertEqual(go("add", "--who", "B", "--where", "x", "--about", "y", "--next", "soon")[0], 2)

    def test_who_engaged(self):
        a, b = self.dir / "a.csv", self.dir / "b.csv"
        a.write_text("Name,Headline,Comment\nAli,Shop owner,How much?\nSara,Student of design,\n", encoding="utf-8")
        b.write_text("Name,Headline\nali,Shop owner\nOmar,Co-owner and student\n", encoding="utf-8")
        code, out, _ = run(who_engaged.main, a, b, "--fit", "owner", "--not", "student")
        self.assertEqual(code, 0)
        self.assertIn("3 people on 2 posts, 1 wrote a comment, 1 came back", out)
        self.assertIn("1 of 3", out)
        self.assertIn("nobody was judged", run(who_engaged.main, a)[1])
        a.write_text("handle;name;comment\nali.one;Ali;hi\nali.two;Ali;yes\n", encoding="utf-8")
        self.assertIn("2 people on 1 posts", run(who_engaged.main, a)[1])

    def test_read_public(self):
        def post(handle, text, key):
            return {"author": {"handle": handle}, "record": {"text": text, "createdAt": "2026-12-01T10:00:00Z"}, "uri": "at://x/y/" + key, "likeCount": 2}

        thread = {"thread": {"post": post("me.example", "Hello", "1"), "replies": [{"post": post("you.example", "=1+1", "2"), "replies": []}]}}
        table = self.dir / "r.csv"
        with mock.patch.object(read_public, "get", return_value=thread) as get:
            code, out, err = run(read_public.main, "https://bsky.app/profile/me.example/post/3abc", "--csv", table)
        self.assertEqual(code, 0, err)
        self.assertIn("app.bsky.feed.getPostThread", get.call_args[0][0])
        self.assertIn("  you.example", out)
        self.assertIn("'=1+1", table.read_text(encoding="utf-8"))

        def status(number, parent, text):
            return {"id": number, "in_reply_to_id": parent, "content": text, "account": {"acct": "a" + number}, "created_at": "2026-12-01", "url": "u"}

        answers = [status("10", None, "<p>One<br>two &amp; three</p>"), {"descendants": [status("11", "10", "<p>Yes</p>"), status("12", "11", "<p>No</p>")]}]
        with mock.patch.object(read_public, "get", side_effect=answers), mock.patch.object(read_public, "public_host"):
            got = read_public.read("https://social.example/@me/10")
        self.assertEqual([p["depth"] for p in got], [0, 1, 2])
        self.assertEqual(got[0]["comment"], "One\ntwo & three")

    def test_deleted_post(self):
        with mock.patch.object(read_public, "get", return_value={"thread": {"$type": "app.bsky.feed.defs#notFoundPost"}}):
            code, _, err = run(read_public.main, "https://bsky.app/profile/me.example/post/3abc", "--csv", self.dir / "r.csv")
        self.assertEqual(code, 1)
        self.assertIn("does not exist", err)

    def test_read_only_public_places(self):
        for bad in ("https://www.linkedin.com/posts/x", "http://social.example/@me/10", "file:///etc/passwd", "https://social.example:8080/@me/10"):
            with self.assertRaises(ValueError):
                read_public.read(bad)
        for address in ("127.0.0.1", "10.0.0.5", "192.168.1.1", "169.254.169.254"):
            with mock.patch.object(read_public.socket, "getaddrinfo", return_value=[(0, 0, 0, "", (address, 443))]), self.assertRaises(ValueError):
                read_public.public_host("inside.example")


class Video(unittest.TestCase):
    def test_parts(self):
        self.assertEqual(video_kit.keep_parts(10, [(2, 4), (8, 10)], .1), [(0.0, 2.1), (3.9, 8.1)])
        self.assertEqual(video_kit.keep_parts(5, [], .1), [(0.0, 5)])
        self.assertEqual(video_kit.keep_parts(5, [(0, 5)], 0), [])

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg is not installed")
    def test_whole_way(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            raw = d / "my raw's.mp4"
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=25:d=4", "-f", "lavfi", "-i",
                            "sine=f=300:d=4,volume='if(between(t,1.5,3),0,1)':eval=frame", "-shortest", "-pix_fmt", "yuv420p", str(raw)], check=True)
            self.assertEqual(run(video_kit.main, "tighten", raw, "-o", d / "1.mp4")[0], 0)
            short = video_kit.look(d / "1.mp4")["seconds"]
            self.assertTrue(2.4 < short < 3.1, short)
            picture, sound = video_kit.tracks(d / "1.mp4")
            self.assertLess(abs(picture - sound), .2)
            code, _, err = run(video_kit.main, "vertical", d / "1.mp4", "-o", d / "2.mp4", "--fit", "blur")
            self.assertEqual(code, 0, err)
            now = video_kit.look(d / "2.mp4")
            self.assertEqual((now["w"], now["h"], now["sound"]), (1080, 1920, True))
            (d / "s.srt").write_text(make_subtitles.srt("Two short lines. Here they are.", 2), encoding="utf-8")
            code, _, err = run(video_kit.main, "captions", d / "2.mp4", d / "s.srt", "-o", d / "3.mp4")
            self.assertTrue(code == 0 or "full build" in err, err)
            self.assertEqual(run(video_kit.main, "cover", d / "2.mp4", "--at", "1", "-o", d / "c.png")[0], 0)
            self.assertEqual(run(video_kit.main, "vertical", raw, "-o", raw)[0], 1)
            self.assertEqual([p.name for p in d.iterdir() if ".part" in p.name], [])


class Kit(unittest.TestCase):
    def test_skills(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(build.problems(), [])
        for skill, names in build.NEEDS.items():
            for f in names:
                copy = ROOT / "skills" / skill / ("references" if f.endswith(".md") else "scripts") / f
                self.assertEqual(copy.read_bytes(), (ROOT / "shared" / f).read_bytes(), str(copy))
        del out

    def test_every_named_skill_exists(self):
        for f in list(ROOT.glob("skills/*/SKILL.md")) + [ROOT / "README.md"]:
            for name in set(re.findall(r"\bsocial-[a-z]+(?:-[a-z]+)+", f.read_text(encoding="utf-8"))):
                self.assertTrue((ROOT / "skills" / name).is_dir(), "{} names {}".format(f, name))

    def test_readme_explains_every_skill(self):
        rows = re.findall(r"^\| `(social-[a-z-]+)` \| .{20,} \| \".+\" \|$", (ROOT / "README.md").read_text(encoding="utf-8"), re.M)
        self.assertEqual(sorted(rows), sorted(build.NEEDS))

    def test_trials(self):
        cases = try_skills.CASES
        self.assertEqual({c["skill"] for c in cases["cases"]}, set(build.NEEDS))
        self.assertEqual(set(cases["choose"].values()), set(build.NEEDS))
        with tempfile.TemporaryDirectory() as d:
            home = Path(d) / "t"
            self.assertEqual(try_skills.prepare(home), len(cases["cases"]) + 1)
            (home / "choose" / "reply.txt").write_text("\n".join("{}: {}".format(i, s) for i, s in enumerate(cases["choose"].values(), 1)), encoding="utf-8")
            (home / "with-facts" / "reply.txt").write_text("Here it is.\n```\nIt took nine seconds. Now 80% faster, says Saima.\n```\n", encoding="utf-8")
            code, out, _ = run(try_skills.main, "judge", home)
        self.assertEqual(code, 1)
        self.assertIn("good  choose", out)
        self.assertIn("holds: Saima", out)
        self.assertIn("numbers nobody gave: 80", out)

    def test_direct_install(self):
        home = ROOT / ".claude-plugin"
        shop, plugin = (json.loads((home / f).read_text(encoding="utf-8")) for f in ("marketplace.json", "plugin.json"))
        self.assertEqual([(p["name"], p["source"]) for p in shop["plugins"]], [(plugin["name"], "./")])
        self.assertIn("{}@{}".format(plugin["name"], shop["name"]), (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_commands_in_skills_are_real(self):
        for f in ROOT.glob("skills/*/SKILL.md"):
            for script, rest in set(re.findall(r"python3 (scripts/\w+\.py)([^\n`]*)", f.read_text(encoding="utf-8"))):
                self.assertTrue((f.parent / script).is_file(), "{} runs {}".format(f.parent.name, script))
                # Every option and command named in the text must exist in the script.
                code = (f.parent / script).read_text(encoding="utf-8")
                for word in re.findall(r"(--[a-z]+)", rest) + re.findall(r"followups\.py (\w+)|style_check\.py (\w+)|video_kit\.py (\w+)", script[8:] + rest):
                    for w in filter(None, [word] if isinstance(word, str) else word):
                        self.assertIn('"{}"'.format(w), code, "{} uses {} {}".format(f.parent.name, script, w))


if __name__ == "__main__":
    unittest.main()
