"""Quality gate for AI-generated product clips (docs/marketing/AI_VIDEO_WORKFLOW.md).

Usage:
  python marketing_video/ai_clips/qc.py finish RAW.mp4 OUT.mp4      # 1080x1920, 30 fps, H.264, no metadata
  python marketing_video/ai_clips/qc.py check  OUT.mp4 SHOT_ID      # spec check + contact sheet + report JSON

`check` never passes a clip on its own: it writes `<clip>.qc.json` with status
"needs-visual-review" and a contact sheet; a reviewer looks at the sheet against the
shot's checks and the product's must_match list, then sets status to "pass" or "reject".
Needs ffmpeg/ffprobe on PATH and Pillow.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHOTS = HERE / "shots.json"


def load_shots(path: Path = SHOTS) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def shot_by_id(spec: dict, shot_id: str) -> dict:
    for shot in spec["shots"]:
        if shot["id"] == shot_id:
            return shot
    raise KeyError(shot_id)


def probe(path: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
        check=True, capture_output=True, text=True).stdout
    data = json.loads(out)
    video = next(s for s in data["streams"] if s["codec_type"] == "video")
    num, den = (int(x) for x in video.get("r_frame_rate", "0/1").split("/"))
    return {
        "width": int(video["width"]),
        "height": int(video["height"]),
        "seconds": round(float(data["format"]["duration"]), 2),
        "fps": round(num / den, 2) if den else 0.0,
        "codec": video.get("codec_name"),
        "has_audio": any(s["codec_type"] == "audio" for s in data["streams"]),
    }


def spec_problems(meta: dict, output: dict) -> list[str]:
    """Machine-checkable problems against the output spec (size, length, frame rate)."""
    problems = []
    if (meta["width"], meta["height"]) != (output["width"], output["height"]):
        problems.append(f"size {meta['width']}x{meta['height']}, need {output['width']}x{output['height']}")
    if not output["min_seconds"] <= meta["seconds"] <= output["max_seconds"]:
        problems.append(f"length {meta['seconds']} s, need {output['min_seconds']}-{output['max_seconds']} s")
    if abs(meta["fps"] - output["fps"]) > 0.5:
        problems.append(f"frame rate {meta['fps']}, need {output['fps']}")
    if meta["codec"] != "h264":
        problems.append(f"codec {meta['codec']}, need h264")
    return problems


def finish(src: Path, dst: Path, output: dict | None = None) -> None:
    """Fit a raw model clip to the delivery spec: cover-crop to 9:16, 30 fps, trim to max length."""
    output = output or load_shots()["output"]
    w, h = output["width"], output["height"]
    vf = f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},fps={output['fps']},setsar=1"
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-t", str(output["max_seconds"]),
         "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "128k", "-map_metadata", "-1", "-movflags", "+faststart", str(dst)],
        check=True)


def contact_sheet(src: Path, dst: Path, frames: int = 8, thumb_w: int = 270) -> Path:
    """Evenly spaced frames in one row-wrapped sheet, for the visual review."""
    from PIL import Image

    seconds = probe(src)["seconds"]
    with tempfile.TemporaryDirectory() as tmp:
        thumbs = []
        for i in range(frames):
            t = seconds * (i + 0.5) / frames
            f = Path(tmp) / f"{i:02d}.jpg"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", str(src),
                            "-frames:v", "1", "-vf", f"scale={thumb_w}:-2", str(f)], check=True)
            thumbs.append(Image.open(f).convert("RGB"))
        cols = 4
        rows = (len(thumbs) + cols - 1) // cols
        th = thumbs[0].height
        sheet = Image.new("RGB", (cols * thumb_w, rows * th), "white")
        for i, im in enumerate(thumbs):
            sheet.paste(im, ((i % cols) * thumb_w, (i // cols) * th))
        sheet.save(dst, quality=85)
    return dst


def check(clip: Path, shot_id: str, spec: dict | None = None) -> dict:
    spec = spec or load_shots()
    shot = shot_by_id(spec, shot_id)
    meta = probe(clip)
    sheet = contact_sheet(clip, clip.with_suffix(".sheet.jpg"))
    report = {
        "clip": clip.name,
        "shot": shot_id,
        "asset_id": shot["asset_id"],
        "meta": meta,
        "spec_problems": spec_problems(meta, spec["output"]),
        "contact_sheet": sheet.name,
        "visual_checks": spec["product"]["must_match"] + shot["checks"],
        "never_show": spec["product"]["never_show"],
        "status": "needs-visual-review",
        "reviewer_notes": "",
        "ai_generated": True,
        "simulated": 1,
    }
    clip.with_suffix(".qc.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main(argv: list[str]) -> int:
    if len(argv) == 4 and argv[1] == "finish":
        finish(Path(argv[2]), Path(argv[3]))
        return 0
    if len(argv) == 4 and argv[1] == "check":
        report = check(Path(argv[2]), argv[3])
        print(json.dumps({k: report[k] for k in ("clip", "meta", "spec_problems", "status")}, indent=2))
        return 1 if report["spec_problems"] else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
