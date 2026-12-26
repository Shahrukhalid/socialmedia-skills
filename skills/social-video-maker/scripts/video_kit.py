#!/usr/bin/env python3
"""Turn a phone or screen recording into a finished vertical video, on this computer.

    python3 video_kit.py check raw.mp4                          size, length, sound
    python3 video_kit.py tighten raw.mp4 -o 1.mp4               cut long pauses
    python3 video_kit.py vertical 1.mp4 -o 2.mp4 --fit blur     1080 x 1920, even loudness
    python3 video_kit.py captions 2.mp4 reel.srt -o 3.mp4       burn the subtitles in
    python3 video_kit.py cover 3.mp4 --at 1.5 -o cover.png      one picture

Needs ffmpeg, which is free. The original file is never changed.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from fractions import Fraction
from pathlib import Path


class Problem(Exception):
    pass


def tool(name):
    # Homebrew keeps the full build in a folder of its own.
    full = [Path(p) / name for p in ("/opt/homebrew/opt/ffmpeg-full/bin", "/usr/local/opt/ffmpeg-full/bin")]
    found = next((str(p) for p in full if p.is_file()), None) or shutil.which(name)
    if not found:
        raise Problem("ffmpeg is not installed. Mac: brew install ffmpeg-full. Windows: winget install ffmpeg. Linux: use the package manager.")
    return found


def run(args, cwd=None):
    done = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=cwd, check=False)
    text = done.stderr.decode("utf-8", "replace")
    if done.returncode:
        last = [x for x in text.strip().splitlines() if x.strip()][-2:]
        raise Problem("ffmpeg stopped: " + " ".join(last))
    return done.stdout.decode("utf-8", "replace"), text


def look(file):
    """Return size as shown, length, frame rate and whether there is sound."""
    out, _ = run([tool("ffprobe"), "-v", "error", "-show_streams", "-show_format", "-of", "json", str(file)])
    data = json.loads(out)
    video = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    if not video:
        raise Problem("there is no picture in " + str(file))
    w, h = int(video["width"]), int(video["height"])
    turn = [int(float(d["rotation"])) for d in video.get("side_data_list", []) if "rotation" in d]
    if turn and abs(turn[0]) % 180 == 90:
        w, h = h, w
    num, den = (int(x) for x in video.get("avg_frame_rate", "0/1").split("/"))
    return {"w": w, "h": h, "seconds": float(data["format"].get("duration", 0)), "fps": num / den if den else 0, "rate": Fraction(num, den) if num and den else Fraction(30),
            "sound": any(s["codec_type"] == "audio" for s in data["streams"])}


def tracks(file):
    """Return how long the picture and the sound last, measured one by one."""
    found = []
    for kind in ("v:0", "a:0"):
        out, _ = run([tool("ffprobe"), "-v", "error", "-select_streams", kind, "-show_entries", "packet=pts_time,duration_time", "-of", "csv=p=0", str(file)])
        times = [[float(x) for x in line.split(",")[:2] if re.fullmatch(r"-?[\d.]+", x)] for line in out.split()]
        found.append(max((sum(t) for t in times if t), default=0.0))
    return found


def loudness(file):
    _, text = run([tool("ffmpeg"), "-hide_banner", "-nostats", "-i", str(file), "-map", "0:a:0", "-af", "ebur128", "-f", "null", "-"])
    found = re.findall(r"I:\s+(-?[\d.]+) LUFS", text)
    return float(found[-1]) if found else None


SAVE = ["-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]


def make(args, out):
    """Write to a temporary name first, so a stopped run leaves no broken file."""
    out = Path(out)
    part = out.with_name(out.stem + ".part" + out.suffix)
    try:
        run([tool("ffmpeg"), "-hide_banner", "-y"] + args + [str(part)])
        part.replace(out)
    finally:
        if part.exists():
            part.unlink()


def keep_parts(length, quiet, margin, shortest=.15):
    """From the quiet stretches, work out which parts of the video stay."""
    parts, at = [], 0.0
    for a, b in quiet:
        a, b = a + margin, b - margin
        if b <= a:
            continue
        if a - at >= shortest:
            parts.append((at, a))
        at = b
    if length - at >= shortest:
        parts.append((at, length))
    return parts


def tighten(file, out, pause, level):
    info = look(file)
    if not info["sound"]:
        raise Problem("this video has no sound, so there are no pauses to find")
    _, text = run([tool("ffmpeg"), "-hide_banner", "-nostats", "-i", str(file), "-map", "0:a:0",
                   "-af", "silencedetect=noise={}dB:d={}".format(level, pause), "-f", "null", "-"])
    starts = [max(0.0, float(x)) for x in re.findall(r"silence_start: (-?[\d.]+)", text)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", text)]
    quiet = list(zip(starts, ends + [info["seconds"]] * (len(starts) - len(ends))))
    parts = keep_parts(info["seconds"], quiet, .12)
    if not parts:
        raise Problem("the whole video counts as quiet. Try --level -45")
    if len(parts) == 1 and parts[0][1] - parts[0][0] > info["seconds"] - .1:
        raise Problem("no pause longer than {} seconds was found, so nothing was changed".format(pause))
    # The picture is cut by frame number and the sound here, at the same moments. Letting
    # ffmpeg cut the sound fails in version 8, which leaves it whole without a word.
    rate = info["rate"]
    frames = [(round(a * rate), round(b * rate)) for a, b in parts]
    frames = [(a, b) for a, b in frames if b > a]
    pick = "+".join("between(n,{},{})".format(a, b - 1) for a, b in frames)
    with tempfile.TemporaryDirectory() as tmp:
        whole, short, script = Path(tmp) / "whole.wav", Path(tmp) / "short.wav", Path(tmp) / "cuts.txt"
        run([tool("ffmpeg"), "-hide_banner", "-y", "-i", str(file), "-map", "0:a:0", "-af", "aresample=async=1:first_pts=0",
             "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", str(whole)])
        with wave.open(str(whole)) as src, wave.open(str(short), "wb") as dst:
            dst.setparams(src.getparams())
            for a, b in frames:
                start, left = int(a / rate * 48000), int(b / rate * 48000) - int(a / rate * 48000)
                src.setpos(min(start, src.getnframes()))
                while left > 0:
                    data = src.readframes(min(left, 48000))
                    if not data:
                        # The sound ended before the picture: fill with silence, so nothing shifts.
                        dst.writeframes(bytes(4) * left)
                        break
                    dst.writeframes(data)
                    left -= len(data) // 4
        # A long list of cuts does not fit on a command line, so it goes into a file.
        script.write_text("[0:v:0]fps={}:start_time=0,select='{}',setpts=N/FRAME_RATE/TB[v]".format(rate, pick), encoding="utf-8")
        # ffmpeg renamed this option in version 7.
        for option in ("-/filter_complex", "-filter_complex_script"):
            try:
                make(["-i", str(file), "-i", str(short), option, str(script), "-map", "[v]", "-map", "1:a:0", "-r", str(rate)] + SAVE, out)
                break
            except Problem:
                if option == "-filter_complex_script":
                    raise
    want, got = float(sum(b - a for a, b in frames) / rate), tracks(out)
    if any(abs(x - want) > .25 for x in got):
        raise Problem("the cut went wrong: picture {:.1f} and sound {:.1f} seconds, expected {:.1f}. Do not use {}".format(got[0], got[1], want, out))
    return info["seconds"], look(out)["seconds"], len(frames)


def vertical(file, out, fit, w=1080, h=1920):
    info = look(file)
    if fit == "crop":
        graph = "[0:v:0]scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}[v]"
    else:
        graph = ("[0:v:0]split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=40:2,eq=brightness=-0.12[bg];"
                 "[b]scale={w}:{h}:force_original_aspect_ratio=decrease:flags=lanczos[front];[bg][front]overlay=(W-w)/2:(H-h)/2[v]")
    graph = graph.format(w=w, h=h).replace("[v]", ",setsar=1[v]") if graph.endswith("[v]") else graph
    # The sound format is named before and after: some ffmpeg versions stop without it.
    args = ["-i", str(file), "-filter_complex", graph, "-map", "[v]"]
    if info["sound"]:
        args += ["-map", "0:a:0", "-af", "aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:LRA=11,"
                 "aformat=sample_rates=48000:channel_layouts=stereo"]
    make(args + ["-r", "{:.3f}".format(min(info["fps"] or 30, 60))] + SAVE, out)


def captions(file, srt, out, size, up):
    if not re.search(r"\d\d:\d\d:\d\d,\d{3} --> ", Path(srt).read_text(encoding="utf-8-sig")):
        raise Problem("{} is not a subtitle file".format(srt))
    have, _ = run([tool("ffmpeg"), "-hide_banner", "-filters"])
    if not re.search(r"\ssubtitles\s", have):
        raise Problem("this ffmpeg cannot draw subtitles. Install the full build, on a Mac: brew install ffmpeg-full. "
                      "Or upload the .srt file next to the video: YouTube, LinkedIn and Facebook accept it")
    info = look(file)
    style = "Fontname=Arial,Fontsize={},Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101010,BorderStyle=1,Outline=1.4,Shadow=0,Alignment=2,MarginV={},MarginL=24,MarginR=24".format(size, up)
    with tempfile.TemporaryDirectory() as tmp:
        # A plain name in a folder of its own: no trouble with spaces, colons or quotes.
        shutil.copy(srt, Path(tmp) / "s.srt")
        full = Path(out).resolve()
        part = full.with_name(full.stem + ".part" + full.suffix)
        try:
            run([tool("ffmpeg"), "-hide_banner", "-y", "-i", str(Path(file).resolve()), "-vf",
                 "subtitles=s.srt:force_style='{}'".format(style), "-map", "0:v:0", "-map", "0:a:0?"] + SAVE[:8] + ["-c:a", "copy", "-movflags", "+faststart", str(part)], cwd=tmp)
            part.replace(full)
        finally:
            if part.exists():
                part.unlink()
    return info


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Make a finished vertical video with ffmpeg.")
    sub = ap.add_subparsers(dest="do", required=True)
    parts = {n: sub.add_parser(n) for n in ("check", "tighten", "vertical", "captions", "cover")}
    for n, p in parts.items():
        p.add_argument("file")
        if n == "captions":
            p.add_argument("srt")
        if n != "check":
            p.add_argument("-o", "--out", required=True)
    parts["tighten"].add_argument("--pause", type=float, default=.7, help="cut pauses longer than this many seconds")
    parts["tighten"].add_argument("--level", type=int, default=-35, help="what counts as quiet, in dB")
    parts["vertical"].add_argument("--fit", choices=("crop", "blur"), default="crop", help="crop fills the screen, blur keeps the whole picture")
    parts["captions"].add_argument("--size", type=int, default=15)
    parts["captions"].add_argument("--up", type=int, default=72, help="distance from the bottom, away from the buttons")
    parts["cover"].add_argument("--at", type=float, default=1)
    a = ap.parse_args(argv)
    try:
        if not Path(a.file).is_file():
            raise Problem("there is no file " + a.file)
        if a.do != "check" and Path(a.out).resolve() == Path(a.file).resolve():
            raise Problem("choose another name for the result, the original stays as it is")
        if a.do == "check":
            i = look(a.file)
            print("{} x {}, {:.1f} seconds, {:.0f} pictures per second".format(i["w"], i["h"], i["seconds"], i["fps"]))
            if i["w"] * 16 != i["h"] * 9:
                print("  not 9:16: use vertical")
            level = loudness(a.file) if i["sound"] else None
            if level is None:
                print("  no sound")
            else:
                print("  loudness {:.0f} LUFS{}".format(level, "" if -17 <= level <= -12 else ", vertical brings it to about -14"))
        elif a.do == "tighten":
            if a.pause < .3:
                raise Problem("--pause must be at least 0.3")
            before, after, n = tighten(a.file, a.out, a.pause, a.level)
            print("Saved {}: {:.1f} -> {:.1f} seconds, {} parts kept".format(a.out, before, after, n))
        elif a.do == "vertical":
            vertical(a.file, a.out, a.fit)
            print("Saved {}: 1080 x 1920".format(a.out))
        elif a.do == "captions":
            captions(a.file, a.srt, a.out, a.size, a.up)
            print("Saved {} with subtitles".format(a.out))
        else:
            if not 0 <= a.at < look(a.file)["seconds"]:
                raise Problem("--at is after the end of the video")
            make(["-ss", str(a.at), "-i", a.file, "-frames:v", "1", "-update", "1"], a.out)
            print("Saved " + a.out)
    except (Problem, OSError, UnicodeDecodeError) as e:
        print("Not done: {}".format(e), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
