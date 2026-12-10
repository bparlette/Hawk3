#!/usr/bin/env python3
"""
tools/render_ep62_sample.py — Turnkey 1080x1920 sample renderer for ep62 (Don McLean).
Downloads ep62 source clips, applies true 9:16 crop + punch-ins, burns 0:00-0:03 hook card,
and mixes VO + 5-second live chorus breathing gap (0:31-0:36).

Usage:
  # Preview immediately with scratch VO (macOS `say`, or espeak-ng/espeak on Linux):
  python3 tools/render_ep62_sample.py --scratch-vo

  # Render with your real human VO or ElevenLabs track (+ optional music bed):
  python3 tools/render_ep62_sample.py --vo path/to/vo.mp3 --music path/to/piano_bed.mp3

Linux patches (2026-12-10, Moth): yt-dlp android extractor args (bot-check),
drawtext fontfile auto-detect (ffmpeg on Linux has no default fontconfig font
in some builds), espeak-ng scratch-VO fallback, Linux install hints.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

# Source clips from ep62 (https://youtube.com/shorts/JqdEe9YTiVs)
CLIPS = {
    "abc7": "https://www.youtube.com/watch?v=q7pQN18yFAs",       # Eyewitness News ABC7NY
    "cbsla": "https://www.youtube.com/watch?v=MkhKufFRAV0",      # CBS LA
    "bbc72": "https://www.youtube.com/watch?v=RciM7P9K3FA",      # BBC Newsnight 1972 live
    "austin_pie": "https://www.youtube.com/watch?v=v5gOTK23Lzw", # Live in Austin - American Pie
    "austin_vin": "https://www.youtube.com/watch?v=XDfgBEB-qEk", # Live in Austin - Vincent
    "et": "https://www.youtube.com/watch?v=UdzknfnfJM4",         # Entertainment Tonight
}

# Beat map (42.0s total). Adjust `src_start` (seconds) to fine-tune exact moments in each clip.
BEATS = [
    # 0:00-0:04 | Open-Loop Hook (white hook card burned 0:00-0:03)
    {"name": "01_hook", "clip": "bbc72", "src_start": 10.0, "dur": 4.0, "zoom": 1.05, "keep_audio": False,
     "vo": "Imagine walking into a record label in 1971 and handing them an eight-and-a-half-minute folk song."},

    # 0:04-0:10 | +30% Wild Setup (115% punch-in)
    {"name": "02_wild", "clip": "abc7", "src_start": 15.0, "dur": 6.0, "zoom": 1.15, "keep_audio": False,
     "vo": "Radio executives should have laughed Don McLean out of the building. That's not a single, that's a bathroom break with a guitar solo."},

    # 0:10-0:17 | Core Fact + Context
    {"name": "03_fact", "clip": "bbc72", "src_start": 45.0, "dur": 7.0, "zoom": 1.00, "keep_audio": False,
     "vo": "Instead, American Pie hijacked Number One, and held the record as the longest chart-topper for almost fifty years. All to honor Buddy Holly, Ritchie Valens, and the Big Bopper."},

    # 0:17-0:24 | Midpoint Detour (130% punch-in)
    {"name": "04_detour", "clip": "cbsla", "src_start": 20.0, "dur": 7.0, "zoom": 1.30, "keep_audio": False,
     "vo": "Side note. Fifty-five years later, it just crossed one billion Spotify streams this year. Meaning kids born in 2005 are still screaming lyrics about a 1959 plane crash at 1 A M."},

    # 0:24-0:31 | The Reveal (Payoff)
    {"name": "05_reveal_a", "clip": "austin_vin", "src_start": 30.0, "dur": 3.5, "zoom": 1.05, "keep_audio": False,
     "vo": "Three months ago, he announced a farewell tour starting this January."},
    {"name": "05_reveal_b", "clip": "et", "src_start": 18.0, "dur": 3.5, "zoom": 1.10, "keep_audio": False,
     "vo": "Today, December 10th, Don McLean died at 81. That tour's never happening."},

    # 0:31-0:36 | 5-SECOND BREATHING GAP (VO muted, live chorus full volume)
    # Tune src_start to hit "So bye-bye, Miss American Pie..." cleanly
    {"name": "06_breathe", "clip": "austin_pie", "src_start": 62.0, "dur": 5.0, "zoom": 1.00, "keep_audio": True,
     "vo": None},

    # 0:36-0:42 | Button Line (hard cut on final word)
    {"name": "07_button", "clip": "austin_pie", "src_start": 120.0, "dur": 6.0, "zoom": 1.08, "keep_audio": False,
     "vo": "The man who named the day the music died just took his final bow, and left the rest of us stuck singing all eight and a half minutes."},
]

HOOK_TEXT = "The 8.5-minute song that broke radio forever"

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
]


def find_font() -> str | None:
    for p in FONT_CANDIDATES:
        if Path(p).exists():
            return p
    return None


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def check_deps() -> None:
    for b in ("yt-dlp", "ffmpeg"):
        if not shutil.which(b):
            sys.exit(
                f"Missing {b}. macOS: brew install ffmpeg yt-dlp | "
                "Linux: sudo apt install ffmpeg && pip install -U yt-dlp"
            )


def download_clips(clip_dir: Path) -> dict[str, Path]:
    clip_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}
    for key, url in CLIPS.items():
        out = clip_dir / f"{key}.mp4"
        if not out.exists():
            print(f"[download] {key} <- {url}")
            run([
                "yt-dlp",
                # Linux/VM patch: default web client hits YouTube bot-check
                # ("Sign in to confirm you're not a bot"); android client works.
                "--extractor-args", "youtube:player_client=android",
                "-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
                "--merge-output-format", "mp4",
                "-o", str(out),
                "--no-warnings",
                url,
            ])
        paths[key] = out
    return paths


def render_beat_video(src: Path, out: Path, start: float, dur: float, zoom: float, keep_audio: bool, add_hook: bool) -> None:
    """True 1080x1920 center crop + optional zoom punch-in + optional 0:00-0:03 hook card."""
    scale_h = int(1920 * zoom)
    vf_parts = [
        f"scale=-2:{scale_h}:flags=lanczos",
        "crop=1080:1920:(iw-1080)/2:(ih-1920)/2",
        "fps=30",
        "setsar=1",
    ]
    if add_hook:
        safe_txt = HOOK_TEXT.replace(":", r"\:").replace("'", r"\'")
        font = find_font()
        font_arg = f"fontfile='{font}':" if font else ""
        vf_parts.append(
            f"drawtext={font_arg}text='{safe_txt}':"
            "x=(w-text_w)/2:y=260:fontsize=46:fontcolor=black:"
            "box=1:boxcolor=white@0.95:boxborderw=24:enable='between(t,0,3.0)'"
        )

    # Bug fix (dry-run verified): all inputs must precede output options;
    # the pasted version put the anullsrc input after -vf/-c:v, which
    # ffmpeg rejects ("Option vf cannot be applied to input url").
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
           "-ss", f"{start:.2f}", "-t", f"{dur:.2f}", "-i", str(src)]
    if not keep_audio:
        cmd += ["-f", "lavfi", "-t", f"{dur:.2f}", "-i", "anullsrc=r=48000:cl=stereo"]
    cmd += [
        "-vf", ",".join(vf_parts),
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
    ]
    if keep_audio:
        # Normalize live chorus to -14 LUFS for the breathing gap
        cmd += ["-af", "loudnorm=I=-14:TP=-1.5:LRA=7", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
    else:
        # Silent stereo track so concat stays aligned
        cmd += ["-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "192k"]

    cmd.append(str(out))
    run(cmd)


def synth_scratch_line(text: str, raw_out: Path) -> None:
    """macOS `say`, else espeak-ng/espeak on Linux."""
    if shutil.which("say"):
        run(["say", "-v", "Alex", "-r", "195", "-o", str(raw_out), text])
    elif shutil.which("espeak-ng"):
        run(["espeak-ng", "-v", "en-us", "-s", "185", "-w", str(raw_out), text])
    elif shutil.which("espeak"):
        run(["espeak", "-v", "en-us", "-s", "185", "-w", str(raw_out), text])
    else:
        sys.exit(
            "--scratch-vo requires macOS `say` or Linux espeak-ng "
            "(sudo apt install espeak-ng). Or pass --vo path/to/voice.mp3."
        )


def build_scratch_vo(work_dir: Path) -> Path:
    """Generate beat-aligned scratch VO (mutes automatically on breathing gap)."""
    vo_parts: list[Path] = []
    for b in BEATS:
        seg_wav = work_dir / f"vo_{b['name']}.wav"
        dur = b["dur"]
        if not b["vo"]:
            run([
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-f", "lavfi", "-t", f"{dur:.2f}", "-i", "anullsrc=r=48000:cl=stereo",
                str(seg_wav),
            ])
        else:
            raw = work_dir / f"vo_{b['name']}_raw.wav"
            synth_scratch_line(b["vo"], raw)
            # Pad or trim to exact beat duration so sync stays locked
            run([
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(raw),
                "-af", f"apad=whole_dur={dur:.2f},atrim=0:{dur:.2f},loudnorm=I=-16:TP=-1.5:LRA=7",
                "-ar", "48000", "-ac", "2", str(seg_wav),
            ])
        vo_parts.append(seg_wav)

    concat_list = work_dir / "vo_concat.txt"
    concat_list.write_text("\n".join(f"file '{p.resolve()}'" for p in vo_parts) + "\n")
    full_vo = work_dir / "scratch_vo.wav"
    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-c:a", "pcm_s16le", str(full_vo),
    ])
    return full_vo


def main() -> None:
    parser = argparse.ArgumentParser(description="Render ep62 1080x1920 sample Short.")
    parser.add_argument("--work-dir", default="work_ep62", help="Working/cache directory")
    parser.add_argument("--out", default="ep62_sample_1080x1920.mp4", help="Final output mp4")
    parser.add_argument("--vo", help="Path to recorded/TTS voiceover audio file")
    parser.add_argument("--scratch-vo", action="store_true", help="Auto-generate scratch VO (macOS say / Linux espeak-ng)")
    parser.add_argument("--music", help="Optional background music bed (auto-ducked & muted on 0:31-0:36)")
    args = parser.parse_args()

    check_deps()
    work_dir = Path(args.work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)

    clip_paths = download_clips(work_dir / "clips")

    # 1. Render each beat to clean 1080x1920
    seg_files: list[Path] = []
    for idx, b in enumerate(BEATS):
        seg_out = work_dir / f"seg_{b['name']}.mp4"
        print(f"[render] {b['name']} ({b['dur']}s, zoom={b['zoom']}x, live_audio={b['keep_audio']})")
        render_beat_video(
            src=clip_paths[b["clip"]],
            out=seg_out,
            start=b["src_start"],
            dur=b["dur"],
            zoom=b["zoom"],
            keep_audio=b["keep_audio"],
            add_hook=(idx == 0),
        )
        seg_files.append(seg_out)

    # 2. Concatenate video + live breathing-gap audio
    concat_txt = work_dir / "video_concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in seg_files) + "\n")
    base_mp4 = work_dir / "base_concat.mp4"
    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
        "-c", "copy", str(base_mp4),
    ])

    # 3. Mix VO + optional music bed (ducking/muting both during 0:31-0:36 breathing gap)
    vo_path = Path(args.vo) if args.vo else (build_scratch_vo(work_dir) if args.scratch_vo else None)
    final_out = Path(args.out)

    if not vo_path and not args.music:
        shutil.copy2(base_mp4, final_out)
        print(f"\nDone (video + live chorus only): {final_out}")
        return

    inputs = ["-i", str(base_mp4)]
    mix_labels = ["[0:a]"]
    fc_parts = []
    idx = 1

    if vo_path:
        inputs += ["-i", str(vo_path)]
        # Hard-mute VO during 31.0-36.0s breathing gap just in case
        fc_parts.append(f"[{idx}:a]volume=0:enable='between(t,31,36)'[vo]")
        mix_labels.append("[vo]")
        idx += 1

    if args.music:
        inputs += ["-stream_loop", "-1", "-i", str(args.music)]
        # Keep bed subtle (-20dB) and mute completely during live chorus (31.0-36.0s)
        fc_parts.append(f"[{idx}:a]atrim=0:42,volume=0.12,volume=0:enable='between(t,31,36)'[bed]")
        mix_labels.append("[bed]")
        idx += 1

    fc_parts.append(f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0[aout]")

    run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        *inputs,
        "-filter_complex", ";".join(fc_parts),
        "-map", "0:v:0", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-shortest", str(final_out),
    ])
    print(f"\nDone! Rendered 1080x1920 sample: {final_out}")


if __name__ == "__main__":
    main()
