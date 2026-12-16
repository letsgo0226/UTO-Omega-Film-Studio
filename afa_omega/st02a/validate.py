"""Independent, bounded AFA-Ω ST02 artifact verification (not artistic appraisal).

Usage: python3 -I validate.py DIR [--video PATH] [--decode-video]
This verifier never renders scenes, uploads media, or uses the network.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image, UnidentifiedImageError

MAX_FRAMES = 360
EXPECTED_SIZE = (640, 360)
EXPECTED_FPS = 12
EXPECTED_HZ = 16000
MAX_MANIFEST = 2 * 1024 * 1024
MAX_PNG = 8 * 1024 * 1024
MAX_WAV = 4 * 1024 * 1024
SHA_RE = re.compile(r"[0-9a-f]{64}\Z")


class ValidationError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValidationError(message)


def read_limited(path: Path, size: int) -> bytes:
    require(path.is_file() and not path.is_symlink(), f"missing or linked file: {path.name}")
    with path.open("rb") as f:
        value = f.read(size + 1)
    require(len(value) <= size, f"oversized file: {path.name}")
    return value


def _valid_sha(text: object) -> bool:
    return isinstance(text, str) and bool(SHA_RE.fullmatch(text))


def verify_frames(folder: Path) -> dict:
    root = folder.resolve()
    require(root.is_dir(), "frame folder missing")
    m = json.loads(read_limited(root / "manifest.json", MAX_MANIFEST))
    require(isinstance(m, dict), "manifest must be object")
    require(m.get("format") == "AFA-ST02-sketch-v1", "unknown manifest format")
    count = m.get("frames")
    require(type(count) is int and 1 <= count <= MAX_FRAMES, "invalid frame count")
    require(type(m.get("fps")) is int and m["fps"] == EXPECTED_FPS, "wrong FPS")
    require(m.get("size") == list(EXPECTED_SIZE), "wrong frame geometry")
    require(type(m.get("score_hz")) is int and m["score_hz"] == EXPECTED_HZ, "wrong audio rate")
    names = m.get("scene_names")
    require(names == ["The ebb", "The seed", "The choice", "The current", "The tide"], "wrong scene list")
    sha_map = m.get("frame_sha256")
    require(isinstance(sha_map, dict), "missing frame hashes")
    expected_names = {f"frame_{i:04d}.png" for i in range(count)}
    require(set(sha_map) == expected_names, "manifest frame index gap or unexpected frame")
    actual_names = {p.name for p in root.glob("frame_*.png")}
    require(actual_names == expected_names, "frame files missing or unexpected")
    require(_valid_sha(m.get("score_sha256")), "invalid WAV digest")
    unique_image_sha = set()
    for i in range(count):
        name = f"frame_{i:04d}.png"
        expected_digest = sha_map[name]
        require(_valid_sha(expected_digest), f"invalid digest: {name}")
        data = read_limited(root / name, MAX_PNG)
        actual_digest = hashlib.sha256(data).hexdigest()
        require(actual_digest == expected_digest, f"SHA-256 mismatch: {name}")
        unique_image_sha.add(actual_digest)
        # Integrity check includes complete PNG decoder verification, not just header bytes.
        from io import BytesIO
        try:
            with Image.open(BytesIO(data)) as im:
                require(im.format == "PNG", f"not PNG: {name}")
                require(im.size == EXPECTED_SIZE, f"bad image dimensions: {name}")
                im.verify()
            with Image.open(BytesIO(data)) as im:
                im.load()
        except (OSError, UnidentifiedImageError, Image.DecompressionBombError) as ex:
            raise ValidationError(f"corrupt image: {name}") from ex
    wav_path = root / "score.wav"
    wav = read_limited(wav_path, MAX_WAV)
    require(hashlib.sha256(wav).hexdigest() == m["score_sha256"], "WAV SHA-256 mismatch")
    try:
        with wave.open(str(wav_path), "rb") as audio:
            require((audio.getnchannels(), audio.getsampwidth(), audio.getframerate(), audio.getcomptype()) == (1, 2, EXPECTED_HZ, "NONE"), "unexpected WAV format")
            samples = audio.getnframes()
            require(samples == round(count * EXPECTED_HZ / EXPECTED_FPS), "WAV length/frame count mismatch")
            require(len(audio.readframes(samples)) == samples * 2, "truncated WAV")
    except (wave.Error, EOFError) as ex:
        raise ValidationError("unreadable WAV") from ex
    return {"frames_verified": count, "distinct_png_digests": len(unique_image_sha),
            "resolution": f"{EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]}",
            "fps": EXPECTED_FPS, "duration_seconds": count / EXPECTED_FPS,
            "wav_samples": samples, "manifest_sha256": hashlib.sha256(read_limited(root / 'manifest.json',MAX_MANIFEST)).hexdigest()}


def verify_mp4(path: Path, count: int, decode_video: bool = False) -> dict:
    require(path.is_file() and not path.is_symlink(), "MP4 file missing or linked")
    require(path.stat().st_size <= 50 * 1024 * 1024, "MP4 exceeds bounded input size")
    require(bool(shutil.which("ffprobe")), "ffprobe is required")
    cmd = ["ffprobe", "-v", "error", "-show_entries",
           "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames",
           "-of", "json", str(path)]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=20, check=True)
        report = json.loads(p.stdout)
    except (subprocess.SubprocessError, json.JSONDecodeError) as ex:
        raise ValidationError("ffprobe failed") from ex
    streams = report.get("streams", [])
    video = [s for s in streams if s.get("codec_type") == "video"]
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    require(len(video) == 1 and len(audio) == 1, "expected exactly one video and one audio stream")
    v, a = video[0], audio[0]
    require(v.get("codec_name") == "h264" and a.get("codec_name") == "aac", "unexpected codecs")
    require((v.get("width"),v.get("height")) == EXPECTED_SIZE, "wrong encoded dimensions")
    require(v.get("r_frame_rate") == "12/1", "wrong encoded framerate")
    require(v.get("nb_frames") == str(count), "wrong encoded frame count")
    require(abs(float(report["format"]["duration"]) - count / EXPECTED_FPS) < .03, "wrong MP4 duration")
    if decode_video:
        require(bool(shutil.which("ffmpeg")), "ffmpeg is required for decode")
        cmd = ["ffmpeg", "-hide_banner", "-nostdin", "-v", "error", "-xerror", "-i", str(path),
               "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"]
        try:
            p = subprocess.run(cmd, capture_output=True, timeout=50)
        except subprocess.TimeoutExpired as ex:
            raise ValidationError("MP4 decode timeout") from ex
        require(p.returncode == 0, "MP4 failed full-stream decoding")
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    return {"video_verified": True, "full_decode": bool(decode_video),
            "video_sha256": digest, "video_bytes": path.stat().st_size}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--decode-video", action="store_true")
    args = parser.parse_args()
    try:
        result = verify_frames(args.folder)
        if args.video:
            result.update(verify_mp4(args.video, result["frames_verified"], args.decode_video))
        elif args.decode_video:
            raise ValidationError("--decode-video requires --video")
    except (ValidationError, OSError, ValueError, json.JSONDecodeError) as ex:
        print(json.dumps({"ok": False, "error": str(ex)}, ensure_ascii=False))
        return 2
    print(json.dumps({"ok": True, **result}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
