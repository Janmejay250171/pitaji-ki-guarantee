import asyncio
import json
import subprocess
import time
from pathlib import Path

import edge_tts
from pydub import AudioSegment
from pydub.silence import detect_leading_silence, split_on_silence

ROOT_DIR = Path(__file__).resolve().parent
CANDIDATE_INPUTS = [
    ROOT_DIR / "pitaji-ki-guarantee-walkthrough_2.mp4",
    ROOT_DIR / "pitaji-ki-guarantee-walkthrough.mp4",
]
FINAL_MP4 = ROOT_DIR / "pitaji-ki-guarantee-final.mp4"
VO_DIR = ROOT_DIR / "_vo_clips"

VOICE = "en-IN-PrabhatNeural"
BASE_RATE = "+12%"
TARGET_DURATION_SEC = 75.0

SCENES = [
    {
        "id": 1,
        "start": 0.5,
        "window_end": 13.0,
        "text": (
            "Gen Z students don't buy term insurance out of fear of dying — "
            "they fear burdening their parents. During the four-year college moratorium, "
            "zero percent principal is repaid, leaving Pita-jee's 15 lakh rupee "
            "retirement FD one hundred percent exposed."
        ),
    },
    {
        "id": 2,
        "start": 13.6,
        "window_end": 26.0,
        "text": (
            "With Pita-jee Ki Guarantee, a group credit-life shield attaches automatically "
            "at S-B-I loan sanction for just 95 rupees a month — protecting Pita-jee's "
            "FD completely, and sending an instant DigiLocker shield straight to his WhatsApp."
        ),
    },
    {
        "id": 3,
        "start": 26.6,
        "window_end": 37.0,
        "text": (
            "Whether it's a 22 lakh rupee MBA home-paper collateral, or a 6.5 lakh rupee "
            "co-signed B.Sc loan, the shield adapts seamlessly to every Indian family "
            "and R-B-I collateral tier."
        ),
    },
    {
        "id": 4,
        "start": 37.6,
        "window_end": 52.0,
        "text": (
            "The real breakthrough happens on First Salary Day at age 22. The moment "
            "65 thousand rupees hits Aarav's S-B-I account, his reducing loan cover converts "
            "in one tap into a personal 30-year level-term policy — with zero fresh medical tests."
        ),
    },
    {
        "id": 5,
        "start": 52.6,
        "window_end": 64.0,
        "text": (
            "Graduates lock in dirt-cheap age-22 rates till age 52 or 60, scale cover "
            "up to 2x with zero underwriting friction, and activate lifelong protection "
            "in a single tap."
        ),
    },
    {
        "id": 6,
        "start": 64.5,
        "window_end": 75.0,
        "text": (
            "For S-B-I Life, this delivers near-zero CAC inside S-B-I's 40,000-plus "
            "branch funnel, 88 percent plus salary auto-debit persistency, and high "
            "30-year retail LTV. Pita-jee ka bojh, ab S-B-I Life ka bharosa."
        ),
    },
]


def trim_and_tighten(seg: AudioSegment, silence_thresh: float = -44.0) -> AudioSegment:
    lead = detect_leading_silence(seg, silence_threshold=silence_thresh, chunk_size=10)
    trail = detect_leading_silence(seg.reverse(), silence_threshold=silence_thresh, chunk_size=10)
    lead = max(0, lead - 35)
    trail = max(0, trail - 50)
    end_idx = len(seg) - trail if trail > 0 else len(seg)
    trimmed = seg[lead:end_idx]

    # Compress overly long internal TTS pauses (>240ms) down to crisp natural ~120ms breaths
    chunks = split_on_silence(
        trimmed,
        min_silence_len=240,
        silence_thresh=silence_thresh,
        keep_silence=55,
    )
    if len(chunks) <= 1:
        return trimmed
    rejoined = chunks[0]
    gap = AudioSegment.silent(duration=70, frame_rate=trimmed.frame_rate)
    for c in chunks[1:]:
        rejoined = rejoined + gap + c
    return rejoined


def time_fit_segment(seg: AudioSegment, sid: int, max_dur: float) -> AudioSegment:
    dur_s = len(seg) / 1000.0
    if dur_s <= max_dur:
        return seg

    tempo = dur_s / max_dur
    # FFmpeg atempo preserves pitch naturally across 0.5–2.0x
    in_wav = VO_DIR / f"_fit_in_{sid}.wav"
    out_wav = VO_DIR / f"_fit_out_{sid}.wav"
    seg.export(str(in_wav), format="wav")
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(in_wav),
            "-af", f"atempo={tempo:.4f}",
            "-ar", "44100", "-ac", "2",
            str(out_wav),
        ],
        capture_output=True,
        check=True,
    )
    fitted = AudioSegment.from_file(str(out_wav))
    print(f"  -> Applied pitch-preserving atempo={tempo:.3f}x -> {len(fitted)/1000.0:.2f}s")
    return fitted


async def synth_with_retry(text: str, out_mp3: Path, rate: str, retries: int = 4):
    if out_mp3.exists() and out_mp3.stat().st_size > 2000:
        print(f"Using cached {out_mp3.name}")
        return
    for attempt in range(1, retries + 1):
        try:
            communicate = edge_tts.Communicate(text=text, voice=VOICE, rate=rate)
            await communicate.save(str(out_mp3))
            if out_mp3.exists() and out_mp3.stat().st_size > 2000:
                return
        except Exception as exc:
            wait_s = attempt * 3.0
            print(f"TTS attempt {attempt}/{retries} failed ({exc}); retrying in {wait_s:.0f}s...")
            await asyncio.sleep(wait_s)
    raise RuntimeError(f"Failed to synthesize {out_mp3.name} after {retries} attempts.")


async def generate_all_scenes():
    VO_DIR.mkdir(exist_ok=True)
    clips = []

    for idx, scene in enumerate(SCENES):
        sid = scene["id"]
        start = scene["start"]
        win_end = scene["window_end"]
        tail_margin = 0.70 if sid == 6 else 0.85
        max_dur = (win_end - start) - tail_margin

        mp3_path = VO_DIR / f"scene_{sid}_p12.mp3"
        if idx > 0 and not (mp3_path.exists() and mp3_path.stat().st_size > 2000):
            await asyncio.sleep(1.8)

        await synth_with_retry(scene["text"], mp3_path, BASE_RATE)
        raw_seg = AudioSegment.from_file(str(mp3_path))
        tight_seg = trim_and_tighten(raw_seg)
        print(
            f"Scene {sid} natural={len(raw_seg)/1000.0:.2f}s, tightened={len(tight_seg)/1000.0:.2f}s "
            f"(window max {max_dur:.2f}s)"
        )
        fitted_seg = time_fit_segment(tight_seg, sid, max_dur)
        print(
            f"Scene {sid} final={len(fitted_seg)/1000.0:.2f}s "
            f"({start:.2f}s -> {start + len(fitted_seg)/1000.0:.2f}s / {win_end:.2f}s)"
        )
        clips.append((scene, fitted_seg))

    return clips


def build_master_and_export(source_mp4: Path, clips):
    total_ms = int(TARGET_DURATION_SEC * 1000)
    vo_timeline = AudioSegment.silent(duration=total_ms, frame_rate=44100).set_channels(2)

    for scene, seg in clips:
        pos_ms = int(scene["start"] * 1000)
        seg_stereo = seg.set_frame_rate(44100).set_channels(2)
        vo_timeline = vo_timeline.overlay(seg_stereo, position=pos_ms)

    vo_raw_wav = VO_DIR / "_vo_raw.wav"
    vo_master_wav = VO_DIR / "_vo_master.wav"
    sfx_raw_wav = VO_DIR / "_sfx_raw.wav"
    vo_timeline.export(str(vo_raw_wav), format="wav")

    # Broadcast studio condenser EQ, compression, and -16 LUFS normalization
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(vo_raw_wav),
            "-af",
            "highpass=f=85,acompressor=threshold=-18dB:ratio=2.5:attack=15:release=150,loudnorm=I=-16:TP=-1.5:LRA=9",
            "-ar", "44100", "-ac", "2",
            str(vo_master_wav),
        ],
        capture_output=True,
        check=True,
    )

    # Extract existing UI SFX audio from source video
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(source_mp4),
            "-vn", "-ar", "44100", "-ac", "2",
            str(sfx_raw_wav),
        ],
        capture_output=True,
        check=True,
    )

    # Mix: preserve existing video (-c:v copy), duck SFX cleanly under -16 LUFS VO, AAC 192k stereo, 75.0s
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(source_mp4),
            "-i", str(vo_master_wav),
            "-i", str(sfx_raw_wav),
            "-filter_complex",
            (
                "[2:a]volume=-4dB[sfx_low];"
                "[sfx_low][1:a]sidechaincompress=threshold=0.02:ratio=3:attack=15:release=250[sfx_ducked];"
                "[1:a][sfx_ducked]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]"
            ),
            "-map", "0:v:0",
            "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "44100",
            "-ac", "2",
            "-t", "75.0",
            "-movflags", "+faststart",
            str(FINAL_MP4),
        ],
        capture_output=True,
        check=True,
    )


def verify_final_mp4(path: Path):
    probe = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels,bit_rate",
            "-of", "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    info = json.loads(probe.stdout)
    print("\n=== FFPROBE METADATA ===")
    print(json.dumps(info, indent=2))

    vol = subprocess.run(
        [
            "ffmpeg",
            "-i", str(path),
            "-af", "volumedetect",
            "-f", "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    print("\n=== AUDIO LOUDNESS & CLIPPING CHECK ===")
    for line in vol.stderr.splitlines():
        if "max_volume" in line or "mean_volume" in line:
            print(line.strip())


def cleanup_temp():
    if VO_DIR.exists():
        for p in VO_DIR.iterdir():
            p.unlink()
        VO_DIR.rmdir()


def main():
    source_mp4 = next((p for p in CANDIDATE_INPUTS if p.exists()), None)
    if not source_mp4:
        raise FileNotFoundError("Could not find walkthrough MP4 in workspace.")
    print(f"Using source video: {source_mp4.name}")

    clips = asyncio.run(generate_all_scenes())
    build_master_and_export(source_mp4, clips)
    verify_final_mp4(FINAL_MP4)
    cleanup_temp()
    print(f"\nSUCCESS: Final studio voiceover MP4 ready at {FINAL_MP4}")


if __name__ == "__main__":
    main()
