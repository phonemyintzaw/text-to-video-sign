import os
import subprocess
import uuid

OUTPUT_DIR = os.environ.get("SHARED_OUTPUT_DIR", "/shared/outputs")
FINGERSPELLING_LEXICON = "/usr/local/lib/python3.11/site-packages/spoken_to_signed/assets/fingerspelling_lexicon"


def translate(text: str) -> dict:
    filename = f"{uuid.uuid4().hex}.pose"
    output_path = os.path.join(OUTPUT_DIR, filename)

    result = subprocess.run(
        [
            "text_to_gloss_to_pose",
            "--text", text,
            "--glosser", "simple",
            "--spoken-language", "en",
            "--signed-language", "ase",
            "--lexicon", FINGERSPELLING_LEXICON,
            "--pose", output_path,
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

    return {
        "status": "ok",
        "source_text": text,
        "signed_language": "ase",
        "pose_file": filename,
        "message": "ok",
    }
