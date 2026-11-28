"""Local, consent-based face matching demo. Not for surveillance or decisions."""

from __future__ import annotations

import hmac
import io
import os
import re
import secrets
from pathlib import Path

import cv2
import numpy as np
from flask import Flask, flash, redirect, render_template, request, session, url_for
from PIL import Image, UnidentifiedImageError

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data" / "enrolled"
DATA_DIR.mkdir(parents=True, exist_ok=True)
MAX_BYTES = 8 * 1024 * 1024
FACE_SIZE = (160, 160)

app = Flask(__name__)
app.secret_key = os.environ.get("FACE_DEMO_SECRET") or secrets.token_hex(32)
app.config.update(
    MAX_CONTENT_LENGTH=MAX_BYTES,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)

CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
DETECTOR = cv2.CascadeClassifier(CASCADE_PATH)


def csrf_token() -> str:
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
    return token


def require_csrf() -> None:
    expected = session.get("csrf_token", "")
    supplied = request.form.get("csrf_token", "")
    if not expected or not hmac.compare_digest(expected, supplied):
        raise ValueError("Your form session expired. Refresh the page and try again.")


def read_face(file_storage) -> np.ndarray:
    if file_storage is None or not file_storage.filename:
        raise ValueError("Choose an image file first.")
    raw = file_storage.read(MAX_BYTES + 1)
    if not raw or len(raw) > MAX_BYTES:
        raise ValueError("Choose an image smaller than 8 MB.")
    try:
        image = Image.open(io.BytesIO(raw)).convert("RGB")
    except (UnidentifiedImageError, OSError):
        raise ValueError("That file is not a supported image.")
    gray = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2GRAY)
    faces = DETECTOR.detectMultiScale(
        gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60)
    )
    if len(faces) != 1:
        raise ValueError("Use a clear image with exactly one detectable face.")
    x, y, width, height = faces[0]
    return cv2.resize(gray[y : y + height, x : x + width], FACE_SIZE)


def safe_name(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", value.strip()).strip("_-")[:48]
    if not slug:
        raise ValueError("Enter a display name using letters or numbers.")
    return slug


def enrolled_people() -> list[str]:
    return sorted(path.stem for path in DATA_DIR.glob("*.png"))


def render_home(result=None):
    return render_template(
        "index.html",
        result=result,
        people=enrolled_people(),
        csrf_token=csrf_token(),
    )


@app.get("/")
def home():
    return render_home()


@app.post("/enroll")
def enroll():
    try:
        require_csrf()
        if request.form.get("consent") != "yes":
            raise ValueError("Confirm that you have permission to use this person's photo.")
        name = safe_name(request.form.get("name", ""))
        face = read_face(request.files.get("photo"))
        destination = DATA_DIR / f"{name}.png"
        if destination.exists():
            raise ValueError("That display name is already enrolled. Delete it to replace it.")
        if not cv2.imwrite(str(destination), face):
            raise ValueError("Could not save the face crop locally.")
        flash(f"Enrolled {name}. The face crop is stored on this computer.")
    except (ValueError, cv2.error) as exc:
        flash(str(exc))
    return redirect(url_for("home"))


@app.post("/match")
def match():
    try:
        require_csrf()
        query = read_face(request.files.get("photo"))
        files = sorted(DATA_DIR.glob("*.png"))
        if not files:
            raise ValueError("Enroll a consenting participant first.")
        images = [cv2.imread(str(path), cv2.IMREAD_GRAYSCALE) for path in files]
        labels = np.arange(len(files), dtype=np.int32)
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.train(images, labels)
        label, distance = recognizer.predict(query)
        detail = f"LBPH distance {distance:.1f} · lower is closer; this is not a confidence score."
        if distance < 65:  # Heuristic only; not calibrated as a probability.
            result = {"title": f"Possible match: {files[label].stem}", "detail": detail}
        else:
            result = {"title": "No close match in the enrolled set", "detail": detail}
        return render_home(result)
    except (ValueError, cv2.error, TypeError, IndexError) as exc:
        flash(str(exc) or "Could not compare this image.")
        return redirect(url_for("home"))


@app.post("/delete/<name>")
def delete_person(name: str):
    try:
        require_csrf()
        candidate = next((p for p in DATA_DIR.glob("*.png") if p.stem == name), None)
        if candidate:
            candidate.unlink()
            flash(f"Deleted the stored face crop for {name}.")
        else:
            flash("Profile not found.")
    except ValueError as exc:
        flash(str(exc))
    return redirect(url_for("home"))


if __name__ == "__main__":
    # Loopback only: this development server is not exposed to the network.
    app.run(host="127.0.0.1", port=5000, debug=False)

