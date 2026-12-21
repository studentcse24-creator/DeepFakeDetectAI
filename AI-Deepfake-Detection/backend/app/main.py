import os, tempfile
from datetime import datetime, timezone
from pathlib import Path
import cv2, librosa, numpy as np
from PIL import Image, UnidentifiedImageError
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from .database import get_collection
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI(title="AI Deepfake Detection API", version="1.0.0", description="Media inspection starter; no trained deepfake classifier is included.")
# Locate the frontend folder
BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = BASE_DIR / "frontend"

# Serve CSS and JavaScript files
app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static"
)
origins = [x.strip() for x in os.getenv("FRONTEND_ORIGIN", "http://localhost:3000").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["*"])
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "50"))
ALLOWED = {"image": {".jpg", ".jpeg", ".png", ".webp", ".bmp"}, "video": {".mp4", ".mov", ".avi", ".mkv", ".webm"}, "audio": {".wav", ".mp3", ".m4a", ".ogg", ".flac"}}

def media_kind(filename):
    ext = Path(filename).suffix.lower()
    for kind, exts in ALLOWED.items():
        if ext in exts: return kind
    raise HTTPException(415, "Unsupported file type. Upload an image, video, or audio file.")

def inspect_image(path):
    try:
        with Image.open(path) as im:
            w, h = im.size; fmt = im.format or "Unknown"
            return "Image", {"format": fmt, "width": w, "height": h, "mode": im.mode}, f"Image inspected: {w} × {h} pixels ({fmt})."
    except (UnidentifiedImageError, OSError) as e:
        raise HTTPException(400, "Could not read this image.") from e

def inspect_video(path):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened(): raise HTTPException(400, "Could not open this video.")
    try:
        frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); fps = float(cap.get(cv2.CAP_PROP_FPS) or 0)
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        if frames <= 0: raise HTTPException(400, "No video frames could be read.")
        count = min(10, frames); indexes = np.linspace(0, frames - 1, count, dtype=int); sampled = 0
        for i in indexes:
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(i)); ok, _ = cap.read(); sampled += int(ok)
        duration = frames / fps if fps > 0 else None
        details = {"width": w, "height": h, "fps": round(fps, 2), "frame_count": frames, "duration_seconds": round(duration, 2) if duration else None, "sampled_frames": sampled}
        return "Video", details, f"Video inspected: {sampled} sampled frames read from {frames} total frames."
    finally: cap.release()

def inspect_audio(path):
    try:
        audio, sr = librosa.load(path, sr=16000, mono=True)
        if audio.size == 0: raise HTTPException(400, "Audio file is empty.")
        duration = float(librosa.get_duration(y=audio, sr=sr)); mfcc = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13)
        return "Audio", {"duration_seconds": round(duration, 2), "sample_rate_hz": sr, "mfcc_features": int(mfcc.shape[0])}, f"Audio inspected: {duration:.2f} seconds; extracted 13 MFCC feature coefficients."
    except HTTPException: raise
    except Exception as e: raise HTTPException(400, f"Could not process audio: {str(e)[:160]}") from e

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(str(FRONTEND_DIR / "index.html"))

@app.get("/health")
def health(): return {"status": "ok", "database_connected": get_collection() is not None}

@app.post("/api/analyze")
async def analyze(file: UploadFile = File(...)):
    filename = Path(file.filename or "upload").name; kind = media_kind(filename); content = await file.read()
    if not content: raise HTTPException(400, "The uploaded file is empty.")
    if len(content) > MAX_UPLOAD_MB * 1024 * 1024: raise HTTPException(413, f"File exceeds {MAX_UPLOAD_MB} MB limit.")
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(filename).suffix.lower()) as tmp:
            tmp.write(content); temp_path = tmp.name
        media_type, details, summary = {"image": inspect_image, "video": inspect_video, "audio": inspect_audio}[kind](temp_path)
        record = {"filename": filename, "media_type": media_type, "status": "NOT_DETERMINED", "summary": summary, "details": details, "created_at": datetime.now(timezone.utc).isoformat()}
        collection = get_collection()
        if collection is not None:
            inserted = collection.insert_one(record.copy()); record["id"] = str(inserted.inserted_id)
        else:
            record["id"] = None; record["database_note"] = "MongoDB is not configured or unreachable; this result was not saved."
        return {**record, "warning": "No trained deepfake detector is connected. This result does not determine whether media is real or fake."}
    finally:
        if temp_path and os.path.exists(temp_path): os.remove(temp_path)

@app.get("/api/history")
def history(limit: int = 20):
    collection = get_collection(); limit = max(1, min(limit, 100))
    if collection is None: return {"items": [], "database_connected": False}
    docs = list(collection.find({}, {"filename": 1, "media_type": 1, "status": 1, "summary": 1, "created_at": 1}).sort("_id", -1).limit(limit))
    for d in docs: d["id"] = str(d.pop("_id"))
    return {"items": docs, "database_connected": True}
