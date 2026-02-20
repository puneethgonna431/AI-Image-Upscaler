# backend/process.py
from typing import Optional
import sys
from pathlib import Path
from .pipeline import process_image as pipeline_process_image, process_video as pipeline_process_video

def process_image(input_path: str, output_dir: Optional[str] = None, face_enhance: bool = False, denoise: bool = False, model: str = "realesrgan", scale: int = 4):
    """
    Thin wrapper used by app.py / frontend.
    If output_dir not provided, uses outputs/images/.
    Returns the path to the upscaled image (string) or raises.
    """
    base = Path(__file__).resolve().parent.parent
    if output_dir is None:
        out = base / "outputs" / "images"
    else:
        out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    # call pipeline
    return pipeline_process_image(
        model_name=model,
        input_path=str(input_path),
        output_dir=str(out),
        face_enhance=face_enhance,
        denoise=denoise,
        scale=scale,
        python_exe=sys.executable
    )


def process_video(input_path: str, output_dir: Optional[str] = None, model: str = "realesrgan", face_enhance: bool = False, denoise: bool = False, use_rife: bool = True, scale: int = 4):
    """
    Thin wrapper used by app.py / frontend.
    Returns path to upscaled video.
    """
    base = Path(__file__).resolve().parent.parent
    if output_dir is None:
        out = base / "outputs" / "videos"
    else:
        out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    return pipeline_process_video(
        model_name=model,
        input_path=str(input_path),
        output_dir=str(out),
        face_enhance=face_enhance,
        denoise=denoise,
        use_rife=use_rife,
        scale=scale,
        python_exe=sys.executable
    )
