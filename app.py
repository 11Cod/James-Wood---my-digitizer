from io import BytesIO
import warnings

from flask import Flask, jsonify, render_template, request, send_file
from PIL import Image, UnidentifiedImageError

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024 * 1024


@app.route("/")
def index():
    return render_template("index.html")


@app.post("/convert-tiff")
def convert_tiff():
    uploaded = request.files.get("image")
    if uploaded is None or not uploaded.filename:
        return jsonify(error="Choose a TIFF image to upload."), 400

    extension = uploaded.filename.rsplit(".", 1)[-1].lower() if "." in uploaded.filename else ""
    if extension not in {"tif", "tiff"}:
        return jsonify(error="Only TIFF images can be converted here."), 400

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(uploaded.stream) as image:
                image.seek(0)
                converted = BytesIO()
                image.convert("RGBA").save(converted, format="PNG")
    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
        ValueError,
    ):
        return jsonify(error="The selected TIFF file could not be decoded."), 400

    converted.seek(0)
    return send_file(converted, mimetype="image/png")


@app.errorhandler(413)
def request_entity_too_large(_error):
    return jsonify(error="The image must be smaller than 32 MB."), 413


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
