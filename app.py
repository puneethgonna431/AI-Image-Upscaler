# app.py (root)
from fastapi import FastAPI, File, UploadFile, Form, Request
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import shutil
import tempfile
import sys
import uvicorn

from backend.pipeline import process_image, AVAILABLE_MODELS
from backend.utils import get_local_ip

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

app = FastAPI(title="AI Upscaler")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATE_DIR))


@app.on_event("startup")
async def startup():
    local_ip = get_local_ip()
    print("\n" + "=" * 60)
    print(" AI Upscaler Started")
    print(f"Local: http://127.0.0.1:7860")
    print(f"LAN:   http://{local_ip}:7860")
    print("=" * 60 + "\n")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "models": AVAILABLE_MODELS})


@app.post("/upscale/image")
async def upscale_image_api(
    file: UploadFile = File(...),
    model: str = Form("realesrgan"),
    face_enhance: bool = Form(False),
    high_detail: bool = Form(False),
    face_engine: str = Form("codeformer"),
    denoise: bool = Form(False),
    scale: int = Form(4),
):
    suffix = Path(file.filename).suffix or ".png"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        shutil.copyfileobj(file.file, tmp)
        input_path = tmp.name

    out_dir = OUTPUT_DIR / "images"
    out_dir.mkdir(parents=True, exist_ok=True)

    try:
        output_path = process_image(
            model_name=model,
            input_path=str(input_path),
            output_dir=str(out_dir),
            face_enhance=bool(face_enhance),
            face_engine=face_engine if face_enhance else None,
            denoise=bool(denoise),
            scale=int(scale),
            python_exe=sys.executable,
            high_detail=bool(high_detail),
        )

        return FileResponse(output_path, media_type="image/png", filename=Path(output_path).name)

    except Exception as e:
        print(" ERROR UPSCALING IMAGE:", e)
        import traceback
        traceback.print_exc()
        return JSONResponse({"detail": str(e)}, status_code=500)
    finally:
        try:
            file.file.close()
        except:
            pass


# ---- VIDEO UPSCALE TEMPORARILY DISABLED ----
@app.post("/upscale/video")
async def upscale_video_api():
    return JSONResponse({"detail": "Video upscaling temporarily disabled"}, status_code=501)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=7860)
    args = parser.parse_args()
    uvicorn.run("app:app", host="0.0.0.0", port=args.port, reload=True)
 