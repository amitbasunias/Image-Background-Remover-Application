import io
import os
import time
import uuid
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_from_directory
from PIL import Image

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB upload limit

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
OUTPUT_DIR = BASE_DIR / "static" / "outputs"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Cache loaded models in memory so they aren't reloaded on every request
MODEL_CACHE = {}


def get_rembg_session(model_name: str):
    key = f"rembg_{model_name}"
    if key not in MODEL_CACHE:
        from rembg import new_session
        MODEL_CACHE[key] = new_session(model_name)
    return MODEL_CACHE[key]


def get_transparent_bg_remover(mode: str = "base"):
    key = f"tbg_{mode}"
    if key not in MODEL_CACHE:
        from transparent_background import Remover
        MODEL_CACHE[key] = Remover(mode=mode, device="cpu")
    return MODEL_CACHE[key]


def get_rmbg2_model():
    key = "rmbg2"
    if key not in MODEL_CACHE:
        from torchvision import transforms
        from transformers import AutoModelForImageSegmentation

        model = AutoModelForImageSegmentation.from_pretrained(
            "briaai/RMBG-2.0", trust_remote_code=True
        )
        model.eval()
        transform = transforms.Compose([
            transforms.Resize((1024, 1024)),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ])
        MODEL_CACHE[key] = (model, transform)
    return MODEL_CACHE[key]


def process_image(input_path: Path, output_path: Path, engine: str) -> None:
    """Route image to the selected background removal library/model."""
    if engine in ("rembg_u2net", "rembg_birefnet", "rembg_portrait"):
        from rembg import remove

        model_map = {
            "rembg_u2net": "u2net",
            "rembg_birefnet": "birefnet-general",
            "rembg_portrait": "birefnet-portrait",
        }
        session = get_rembg_session(model_map[engine])

        with open(input_path, "rb") as f:
            img_bytes = f.read()

        result_bytes = remove(img_bytes, session=session)
        img = Image.open(io.BytesIO(result_bytes)).convert("RGBA")
        img.save(output_path, format="PNG")

    elif engine in ("tbg_base", "tbg_fast"):
        mode = "fast" if engine == "tbg_fast" else "base"
        remover = get_transparent_bg_remover(mode=mode)
        img = Image.open(input_path).convert("RGB")
        out = remover.process(img)
        out.save(output_path, format="PNG")

    elif engine == "rmbg2":
        import torch
        from torchvision import transforms

        model, transform = get_rmbg2_model()
        image = Image.open(input_path).convert("RGB")
        input_tensor = transform(image).unsqueeze(0)

        with torch.no_grad():
            preds = model(input_tensor)[-1].sigmoid().cpu()

        mask = transforms.ToPILImage()(preds[0].squeeze()).resize(image.size)
        image.putalpha(mask)
        image.save(output_path, format="PNG")

    else:
        raise ValueError(f"Unknown engine: {engine}")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/remove-bg", methods=["POST"])
def remove_bg():
    if "image" not in request.files:
        return jsonify({"error": "No image file uploaded."}), 400

    file = request.files["image"]
    if not file.filename:
        return jsonify({"error": "Empty filename."}), 400

    engine = request.form.get("engine", "rembg_birefnet")
    file_id = uuid.uuid4().hex[:12]
    ext = Path(file.filename).suffix.lower() or ".png"

    input_filename = f"{file_id}_orig{ext}"
    output_filename = f"{file_id}_{engine}.png"

    input_path = UPLOAD_DIR / input_filename
    output_path = OUTPUT_DIR / output_filename

    file.save(input_path)

    start_time = time.perf_counter()
    try:
        process_image(input_path, output_path, engine)
    except ImportError as exc:
        return jsonify({
            "error": f"Required library not installed for '{engine}': {exc}"
        }), 500
    except Exception as exc:
        return jsonify({"error": f"Processing failed: {exc}"}), 500

    elapsed = round(time.perf_counter() - start_time, 2)

    return jsonify({
        "original_url": f"/static/uploads/{input_filename}",
        "result_url": f"/static/outputs/{output_filename}",
        "download_filename": f"nobg_{Path(file.filename).stem}.png",
        "elapsed_seconds": elapsed,
        "engine": engine,
    })


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)