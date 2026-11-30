
import os
import uuid
import subprocess
from pathlib import Path
from flask import Flask, request, send_file, jsonify

app = Flask(__name__)

UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("separated")

UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024

@app.route("/")
def home():
    return "خادم إزالة الموسيقى يعمل"

@app.route("/remove-music", methods=["POST"])
def remove_music():
    if "audio" not in request.files:
        return jsonify({"error": "لم يتم إرسال ملف صوتي"}), 400

    audio = request.files["audio"]

    if not audio.filename:
        return jsonify({"error": "اختر ملفًا صوتيًا"}), 400

    job_id = str(uuid.uuid4())
    input_path = UPLOAD_DIR / f"{job_id}.audio"

    audio.save(input_path)

    try:
        subprocess.run(
            [
                "python", "-m", "demucs",
                "--two-stems=vocals",
                "-n", "htdemucs",
                str(input_path),
                "-o", str(OUTPUT_DIR)
            ],
            check=True,
            timeout=600
        )

        result = OUTPUT_DIR / "htdemucs" / input_path.stem / "vocals.wav"

        if not result.exists():
            return jsonify({"error": "لم يتم العثور على الصوت المفصول"}), 500

        return send_file(
            result,
            mimetype="audio/wav",
            as_attachment=True,
            download_name="voice.wav"
        )

    except Exception:
        return jsonify({"error": "تعذرت معالجة الصوت"}), 500

    finally:
        if input_path.exists():
            input_path.unlink()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
