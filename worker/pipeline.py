import os
import subprocess
import uuid

from renderer import render_pose_to_video

OUTPUT_DIR = os.environ.get("SHARED_OUTPUT_DIR", "/shared/outputs")
FINGERSPELLING_LEXICON = "/usr/local/lib/python3.11/site-packages/spoken_to_signed/assets/fingerspelling_lexicon"


def translate(text: str) -> dict:
    stem = uuid.uuid4().hex
    pose_file = f"{stem}.pose"
    video_file = f"{stem}.mp4"
    pose_path = os.path.join(OUTPUT_DIR, pose_file)
    video_path = os.path.join(OUTPUT_DIR, video_file)

    result = subprocess.run(
        [
            "text_to_gloss_to_pose",
            "--text", text,
            "--glosser", "simple",
            "--spoken-language", "en",
            "--signed-language", "ase",
            "--lexicon", FINGERSPELLING_LEXICON,
            "--pose", pose_path,
        ],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        return {
            "status": "error",
            "source_text": text,
            "message": result.stderr.strip() or "pipeline failed",
        }

    try:
        render_pose_to_video(pose_path, video_path)
    except Exception as e:
        return {
            "status": "error",
            "source_text": text,
            "message": f"video render failed: {e}",
        }

    return {
        "status": "ok",
        "source_text": text,
        "signed_language": "ase",
        "pose_file": pose_file,
        "video_file": video_file,
        "message": "ok",
    }
