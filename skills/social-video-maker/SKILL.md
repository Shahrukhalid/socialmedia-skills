---
name: social-video-maker
description: Turn a raw phone or screen recording into a finished vertical video on this computer. Cut pauses, reframe, even the sound, burn subtitles, take a cover. Free, with ffmpeg. Use to edit a reel, short or TikTok.
license: MIT
metadata:
  version: "0.3.0"
---

# Social video maker

Works on a recording that exists. For what to say and film, use social-video-script first. Read `references/house-rules.md`.

It needs ffmpeg, a free program. If it is missing, the script says how to get it. Ask before installing anything. The original is never changed: every step writes a new file.

## Steps

1. **Look at it:** `python3 scripts/video_kit.py check raw.mp4`. If you can see pictures, take a cover at three moments and look at them. Otherwise ask what is in it.
2. **Cut the pauses:**

   ```bash
   python3 scripts/video_kit.py tighten raw.mp4 -o 1.mp4 --pause 0.7
   ```

   Pauses that carry a joke or a feeling should stay: use a larger number. In a noisy room, try `--level -30`; for a quiet voice, `--level -45`. Do not use it on music.
3. **Make it vertical**, with even loudness:

   ```bash
   python3 scripts/video_kit.py vertical 1.mp4 -o 2.mp4 --fit crop
   ```

   `crop` for a person in the middle, `blur` for a screen or anything where the edges matter.
4. **Subtitles.** The words must be exactly what is said. If an app on this computer can transcribe, use it. If not, take the script and correct it by ear with the person. Then:

   ```bash
   python3 scripts/make_subtitles.py spoken.txt --seconds 32 -o reel.srt
   python3 scripts/video_kit.py captions 2.mp4 reel.srt -o 3.mp4
   ```

   Make the subtitles after cutting the pauses, never before.
5. **Cover:** `python3 scripts/video_kit.py cover 3.mp4 --at 1.5 -o cover.png`
6. **Check again**, and ask the person to watch it once with sound and once without, to the end.

## Hand over
The finished file, the cover, its length before and after, and what they should look at: subtitle timing, a cut that came too early, faces near the edge.

## Limits
It cannot choose the best sentence, remove a person or rescue bad sound. Say so early. Do not add music without a licence for business use, do not change what somebody said by cutting, and do not alter a real person's face, body or voice.
