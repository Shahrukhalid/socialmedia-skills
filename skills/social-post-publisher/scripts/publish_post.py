#!/usr/bin/env python3
"""Publish an approved text on networks that let you post through their API for free.

    python3 publish_post.py bluesky post.txt                 show what would go out, and its code
    python3 publish_post.py bluesky post.txt --send CODE     publish exactly that
    python3 publish_post.py mastodon post.txt --at 2027-01-31T18:30:00+05:00
    python3 publish_post.py x post.txt                       print a link that opens X with the text filled in

The code belongs to one text, one picture, one account and one time. Change any of them
and the old code stops working, so nothing unseen can go out.

Keys are read from the environment only, never from the command line or a file:
  bluesky   BLUESKY_HANDLE, BLUESKY_APP_PASSWORD   (BLUESKY_SERVER if it is not bsky.social)
  mastodon  MASTODON_SERVER, MASTODON_TOKEN
  telegram  TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT
"""
import argparse
import hashlib
import json
import mimetypes
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_post  # noqa: E402

NEEDS = {
    "bluesky": ("BLUESKY_HANDLE", "BLUESKY_APP_PASSWORD"),
    "mastodon": ("MASTODON_SERVER", "MASTODON_TOKEN"),
    "telegram": ("TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT"),
}
COMPOSE = {
    "x": "https://x.com/intent/post?text=",
    "threads": "https://www.threads.com/intent/post?text=",
}
LOG = Path("social/results/published.jsonl")
MENTION = re.compile(r"(?<![\w@/.])@((?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,})")


class Refused(Exception):
    """The network answered and said no. Nothing was published."""


class Unsure(Exception):
    """The connection broke after sending. The post may be public."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    # A key must never follow a redirect to another address.
    def redirect_request(self, *args, **kwargs):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def call(url, data=None, headers=None, form=None, final=False):
    headers = dict(headers or {})
    if form is not None:
        edge = uuid.uuid4().hex
        chunks = []
        for name, value in form.items():
            if isinstance(value, Path):
                kind = mimetypes.guess_type(value.name)[0] or "application/octet-stream"
                chunks.append('--{}\r\nContent-Disposition: form-data; name="{}"; filename="picture{}"\r\nContent-Type: {}\r\n\r\n'
                              .format(edge, name, value.suffix, kind).encode() + value.read_bytes() + b"\r\n")
            else:
                chunks.append('--{}\r\nContent-Disposition: form-data; name="{}"\r\n\r\n{}\r\n'.format(edge, name, value).encode("utf-8"))
        data = b"".join(chunks) + "--{}--\r\n".format(edge).encode()
        headers["Content-Type"] = "multipart/form-data; boundary=" + edge
    elif isinstance(data, dict):
        data = json.dumps(data, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers, method="POST" if data is not None else "GET")
    try:
        with OPENER.open(request, timeout=60) as answer:
            body = answer.read()
    except urllib.error.HTTPError as e:
        detail = re.sub(r"\s+", " ", e.read(400).decode("utf-8", "replace"))
        if final and e.code >= 500:
            raise Unsure("server error {}".format(e.code))
        raise Refused("{} {}".format(e.code, detail))
    except (OSError, ValueError) as e:
        # Do not print the address: for some networks it holds the key.
        kind = type(getattr(e, "reason", e)).__name__
        if final:
            raise Unsure("no answer ({})".format(kind))
        raise Refused("no connection ({})".format(kind))
    try:
        return json.loads(body or b"{}")
    except ValueError:
        if final:
            raise Unsure("answer not understood")
        raise Refused("answer not understood")


def https(address):
    address = address.strip().rstrip("/")
    if "://" not in address:
        address = "https://" + address
    host = urllib.parse.urlsplit(address)
    if host.scheme != "https" and host.hostname not in ("127.0.0.1", "localhost"):
        raise Refused("the server address must start with https://")
    return address


def facets(text):
    """Mark links and hashtags so they can be tapped. Positions count in bytes."""
    found = []

    def add(start, end, feature):
        a = len(text[:start].encode("utf-8"))
        found.append({"index": {"byteStart": a, "byteEnd": a + len(text[start:end].encode("utf-8"))}, "features": [feature]})

    spans = []
    for m in check_post.URL.finditer(text):
        link = check_post.trim_url(m.group())
        spans.append((m.start(), m.start() + len(link)))
        add(m.start(), m.start() + len(link), {"$type": "app.bsky.richtext.facet#link", "uri": link})
    for m in check_post.HASHTAG.finditer(text):
        if not any(a <= m.start() < b for a, b in spans):
            add(m.start(), m.end(), {"$type": "app.bsky.richtext.facet#tag", "tag": m.group(1)})
    return sorted(found, key=lambda f: f["index"]["byteStart"])


def to_bluesky(text, image, alt, at, key):
    server = https(os.environ.get("BLUESKY_SERVER") or "https://bsky.social")
    me = call(server + "/xrpc/com.atproto.server.createSession",
              {"identifier": os.environ["BLUESKY_HANDLE"], "password": os.environ["BLUESKY_APP_PASSWORD"]})
    auth = {"Authorization": "Bearer " + me["accessJwt"]}
    record = {"$type": "app.bsky.feed.post", "text": text,
              "createdAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    marks = facets(text)
    # @names become links only with the number of the account behind them.
    for m in MENTION.finditer(text):
        try:
            did = call(server + "/xrpc/com.atproto.identity.resolveHandle?handle=" + urllib.parse.quote(m.group(1)), headers=auth)["did"]
        except (Refused, KeyError):
            continue
        start = len(text[:m.start()].encode("utf-8"))
        marks.append({"index": {"byteStart": start, "byteEnd": start + len(m.group().encode("utf-8"))},
                      "features": [{"$type": "app.bsky.richtext.facet#mention", "did": did}]})
    if marks:
        record["facets"] = sorted(marks, key=lambda f: f["index"]["byteStart"])
    if image:
        kind = mimetypes.guess_type(image.name)[0]
        blob = call(server + "/xrpc/com.atproto.repo.uploadBlob", image.read_bytes(), dict(auth, **{"Content-Type": kind}))["blob"]
        record["embed"] = {"$type": "app.bsky.embed.images", "images": [{"alt": alt, "image": blob}]}
    done = call(server + "/xrpc/com.atproto.repo.createRecord",
                {"repo": me["did"], "collection": "app.bsky.feed.post", "record": record}, auth, final=True)
    return "https://bsky.app/profile/{}/post/{}".format(me.get("handle", me["did"]), str(done.get("uri", "")).rsplit("/", 1)[-1])


def to_mastodon(text, image, alt, at, key):
    server = https(os.environ["MASTODON_SERVER"])
    auth = {"Authorization": "Bearer " + os.environ["MASTODON_TOKEN"]}
    body = {"status": text}
    if image:
        body["media_ids"] = [call(server + "/api/v2/media", form={"file": image, "description": alt}, headers=auth)["id"]]
    if at:
        body["scheduled_at"] = at.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    done = call(server + "/api/v1/statuses", body, dict(auth, **{"Idempotency-Key": key}), final=True)
    return done.get("url") or "planned for {}".format(done.get("scheduled_at", at))


def to_telegram(text, image, alt, at, key):
    base = https(os.environ.get("TELEGRAM_API") or "https://api.telegram.org") + "/bot" + os.environ["TELEGRAM_BOT_TOKEN"]
    chat = os.environ["TELEGRAM_CHAT"]
    if image:
        done = call(base + "/sendPhoto", form={"chat_id": chat, "caption": text, "photo": image}, final=True)
    else:
        done = call(base + "/sendMessage", {"chat_id": chat, "text": text}, final=True)
    number = done.get("result", {}).get("message_id", "")
    return "https://t.me/{}/{}".format(chat[1:], number) if chat.startswith("@") else "message {}".format(number)


SEND = {"bluesky": to_bluesky, "mastodon": to_mastodon, "telegram": to_telegram}


def account(network):
    if network == "bluesky":
        return "{} on {}".format(os.environ["BLUESKY_HANDLE"], os.environ.get("BLUESKY_SERVER") or "bsky.social")
    if network == "mastodon":
        return "the account of your token on " + os.environ["MASTODON_SERVER"]
    return "chat " + os.environ["TELEGRAM_CHAT"]


def before(code):
    """Return the last known state of this exact post, or None."""
    state = None
    if LOG.exists():
        for line in LOG.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if row.get("code") == code:
                state = row.get("state")
    return state


def remember(**row):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(dict(time=datetime.now(timezone.utc).isoformat(timespec="seconds"), **row), ensure_ascii=False) + "\n")


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Publish an approved text where posting is free.")
    ap.add_argument("network", choices=sorted(list(SEND) + list(COMPOSE)))
    ap.add_argument("file")
    ap.add_argument("--image", type=Path)
    ap.add_argument("--alt", default="")
    ap.add_argument("--at", help="publish later (Mastodon), like 2027-01-31T18:30:00+05:00")
    ap.add_argument("--limit", type=int, help="your own limit: a Mastodon server, or X Premium")
    ap.add_argument("--send", metavar="CODE", help="publish: the code from the preview")
    a = ap.parse_args(argv)

    def stop(message, code=2):
        print(message, file=sys.stderr)
        return code

    try:
        text = check_post.decode(Path(a.file).read_bytes()).replace("\r\n", "\n").strip()
        picture = a.image.read_bytes() if a.image else b""
    except (OSError, UnicodeDecodeError) as e:
        return stop("Cannot read: {}".format(e))
    if a.image and (mimetypes.guess_type(a.image.name)[0] or "") not in ("image/png", "image/jpeg", "image/webp"):
        return stop("Use a PNG, JPEG or WebP picture.")
    if a.image and a.network != "telegram" and not a.alt.strip():
        return stop("Describe the picture with --alt.")
    if a.limit is not None and (a.limit < 1 or a.network not in ("mastodon", "x")):
        return stop("--limit is only for mastodon or x, and must be 1 or more.")
    kit = Path(__file__).resolve().parent.parent
    if kit in (Path.cwd().resolve(), *Path.cwd().resolve().parents):
        return stop("Run this from the project folder, not from inside the skill: the list of published posts must stay with the project.")
    at = None
    if a.at:
        if a.network != "mastodon":
            return stop("Only Mastodon can plan a post for later here. For the others, use a reminder.")
        try:
            at = datetime.fromisoformat(a.at.replace("Z", "+00:00"))
        except ValueError:
            return stop("Write the time like 2027-01-31T18:30:00+05:00.")
        if not at.tzinfo:
            return stop("Add the time zone, for example +05:00.")
        if at < datetime.now(timezone.utc) + timedelta(minutes=5):
            return stop("The time must be at least five minutes ahead.")

    rules = json.loads(check_post.DATA.read_text(encoding="utf-8"))["platforms"]
    kind = "telegram-photo" if a.network == "telegram" and a.image else a.network
    result = check_post.check(kind, rules[kind], text, limit=a.limit)
    if not result["fits"]:
        return stop("Not ready:\n  " + "\n  ".join(result["errors"]), 1)

    if a.network in COMPOSE:
        if a.send:
            return stop("This script does not publish on {}. Open the link and press the button yourself.".format(rules[a.network]["name"]))
        print("Open this link, look at the text, and press the button yourself:")
        print(COMPOSE[a.network] + urllib.parse.quote(text, safe=""))
        if a.image:
            print("Add the picture by hand: {}".format(a.image))
        return 0

    missing = [n for n in NEEDS[a.network] if not os.environ.get(n)]
    if missing:
        return stop("Not connected. Set these in your own terminal, not in the chat: " + ", ".join(missing))
    seal = hashlib.sha256()
    for part in (a.network, account(a.network), text, a.alt, at.isoformat() if at else "now"):
        seal.update(part.encode("utf-8") + b"\0")
    seal.update(picture)
    code = seal.hexdigest()[:10]

    print("Network: {}\nAccount: {}\nWhen:    {}\nPicture: {}\nLength:  {} of {}\n---\n{}\n---".format(
        rules[kind]["name"], account(a.network), at.isoformat() if at else "now",
        "{} ({})".format(a.image, a.alt or "no alt text") if a.image else "none", result["used"], result["limit"], text))
    state = before(code)
    if state in ("published", "unknown"):
        return stop("This exact post is already marked as {} in {}. Look at the account first. To post it again, change the text.".format(state, LOG), 1)
    if not a.send:
        print("Nothing was sent. After a yes from the owner: --send " + code)
        return 0
    if a.send != code:
        return stop("The code does not match this text, picture, account and time. Look at the preview again.", 1)
    # Written first: if this computer stops in the middle, the post is not sent twice.
    try:
        remember(code=code, state="unknown", network=a.network)
    except OSError as e:
        return stop("Not published: cannot write {} ({}). Without it, a post could go out twice.".format(LOG, type(e).__name__), 1)
    try:
        where = SEND[a.network](text, a.image, a.alt, at, code)
    except Unsure as e:
        return stop("Unclear: {}. The post may be public. Look at the account before trying again.".format(e), 3)
    except (Refused, KeyError) as e:
        remember(code=code, state="refused", network=a.network)
        return stop("Not published: {}".format(e), 1)
    remember(code=code, state="published", network=a.network, where=where)
    print("Published: " + where)
    return 0


if __name__ == "__main__":
    sys.exit(main())
