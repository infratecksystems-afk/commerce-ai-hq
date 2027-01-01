"""AI clip pipeline: shot specs keep the content rules; the quality gate measures clips correctly."""
import importlib.util
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
QC_PATH = ROOT / "marketing_video" / "ai_clips" / "qc.py"
spec_ = importlib.util.spec_from_file_location("ai_clips_qc", QC_PATH)
qc = importlib.util.module_from_spec(spec_)
spec_.loader.exec_module(qc)

BANNED = ("chloramine", "soften", "hard water", "before and after", "removes", "healthier", "cure")
needs_ffmpeg = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")


def test_shots_cover_the_three_requested_clips():
    spec = qc.load_shots()
    assert [s["id"] for s in spec["shots"]] == ["install", "running", "cartridge"]
    assert spec["output"] == {"width": 1080, "height": 1920, "min_seconds": 8, "max_seconds": 12, "fps": 30}
    for shot in spec["shots"]:
        assert 8 <= shot["seconds"] <= 12
        assert shot["asset_id"].startswith("KWV-")
        assert shot["checks"], shot["id"]


def test_prompts_carry_no_claims_text_or_faces():
    spec = qc.load_shots()
    for shot in spec["shots"]:
        text = (shot["start_frame_prompt"] + " " + shot["video_prompt"]).lower()
        for word in BANNED:
            assert word not in text, (shot["id"], word)
    neg = spec["negative_prompt"]
    for word in ("text", "logo", "watermark", "face"):
        assert word in neg


def test_spec_problems():
    out = qc.load_shots()["output"]
    good = {"width": 1080, "height": 1920, "seconds": 10.0, "fps": 30.0, "codec": "h264"}
    assert qc.spec_problems(good, out) == []
    bad = dict(good, width=720, height=1280, seconds=5.0, fps=24.0)
    assert len(qc.spec_problems(bad, out)) == 3


@needs_ffmpeg
def test_finish_and_check_on_a_test_clip(tmp_path):
    raw = tmp_path / "raw.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    "testsrc=size=768x1344:rate=24:duration=13", "-pix_fmt", "yuv420p", str(raw)], check=True)
    out = tmp_path / "clip.mp4"
    qc.finish(raw, out)
    report = qc.check(out, "running")
    assert report["spec_problems"] == []
    assert report["status"] == "needs-visual-review"
    assert report["simulated"] == 1 and report["ai_generated"] is True
    assert (tmp_path / "clip.sheet.jpg").exists()
    assert json.loads((tmp_path / "clip.qc.json").read_text())["asset_id"] == "KWV-013"
