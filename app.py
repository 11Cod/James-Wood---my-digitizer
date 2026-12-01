import base64
import io
import json
import warnings
from pathlib import Path

import streamlit as st
from PIL import Image, ImageOps, UnidentifiedImageError


TEMPLATE_PATH = Path(__file__).parent / "templates" / "index.html"
MAX_UPLOAD_SIZE_MB = 32


def prepare_image(uploaded_bytes: bytes) -> bytes:
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        with Image.open(io.BytesIO(uploaded_bytes)) as image:
            image.seek(0)
            image.load()
            normalized = ImageOps.exif_transpose(image).convert("RGBA")
            output = io.BytesIO()
            normalized.save(output, format="PNG")
    return output.getvalue()


def script_json(value: object) -> str:
    return (
        json.dumps(value)
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def main() -> None:
    st.set_page_config(page_title="Chart Digitizer", page_icon="📈", layout="wide")
    st.title("Chart Digitizer")
    st.caption(
        "Upload a colour or greyscale chart image. The digitizing workspace supports "
        "linear and logarithmic axes, rotated scans, and multiple datasets."
    )

    uploaded_file = st.file_uploader(
        "Chart image (PNG, JPG, GIF, or TIFF)",
        type=["png", "jpg", "jpeg", "gif", "tif", "tiff"],
        max_upload_size=MAX_UPLOAD_SIZE_MB,
        help="Images are processed in memory and are not saved to disk.",
    )
    if uploaded_file is None:
        st.info("Upload a chart image to open the digitizing workspace.")
        return

    try:
        png_bytes = prepare_image(uploaded_file.getvalue())
    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
        ValueError,
    ):
        st.error("The selected file could not be decoded as an image.")
        return

    payload = {
        "dataUrl": "data:image/png;base64," + base64.b64encode(png_bytes).decode("ascii"),
        "fileName": uploaded_file.name,
    }
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    template = template.replace("__STREAMLIT_IMAGE_JSON__", script_json(payload), 1)
    st.iframe(template, alt="Chart digitizing workspace")


if __name__ == "__main__":
    main()
