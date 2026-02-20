# backend/pipeline.py

import subprocess
from pathlib import Path
import shutil
import time
from typing import Optional, List

from .utils import python_executable, ensure_dir

BASE = Path(__file__).resolve().parent.parent  # project root

REAL_ESRGAN_DIR = BASE / "Real-ESRGAN-master"
REAL_ESRGAN_IMG = REAL_ESRGAN_DIR / "inference_realesrgan.py"

SWINIR_SCRIPT = BASE / "SwinIR" / "main_test_swinir.py"
CODEFORMER_SCRIPT = BASE / "CodeFormer" / "inference_codeformer.py"

MODEL_REAL_x4 = BASE / "models" / "RealESRGAN" / "RealESRGAN_x4plus.pth"
MODEL_SWINIR = BASE / "models" / "SwinIR" / "001_classicalSR_DF2K_s64w8_SwinIR-M_x4.pth"

AVAILABLE_MODELS = ["realesrgan", "swinir"]


def _run(cmd: List[str], cwd: Optional[str] = None, timeout: Optional[int] = None):
    print("🔹 Executing:", " ".join(map(str, cmd)))
    start = time.time()
    try:
        subprocess.run(cmd, check=True, cwd=cwd, timeout=timeout)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Command failed (exit {e.returncode}): {' '.join(cmd)}") from e
    finally:
        print(" Finished in %.1f s" % (time.time() - start))


def _find_latest_file(directory: Path, patterns="*"):
    files = sorted(directory.glob(patterns), key=lambda p: p.stat().st_mtime, reverse=True)
    return files[0] if files else None


# ------------------------------------------------------------
# IMAGE UPSCALING (OLD ORIGINAL CODE)
# ------------------------------------------------------------

def process_image(
    model_name: str,
    input_path: str,
    output_dir: str,
    face_enhance: bool = False,
    face_engine: Optional[str] = None,
    denoise: bool = False,
    scale: int = 4,
    python_exe: Optional[str] = None,
    high_detail: bool = False
) -> str:

    python = python_exe or python_executable()
    inp = Path(input_path)
    out_dirp = ensure_dir(Path(output_dir))

    # ================= REAL-ESRGAN =================
    if model_name == "realesrgan":
        cmd = [
            python, str(REAL_ESRGAN_IMG),
            "-n", "RealESRGAN_x4plus",
            "-i", str(inp),
            "-o", str(out_dirp),
            "--model_path", str(MODEL_REAL_x4),
            "--outscale", str(scale),
            "--fp32",
            "-g", "-1",
            "--tile", "256"

        ]

        _run(cmd, cwd=str(REAL_ESRGAN_DIR))

        chosen = _find_latest_file(out_dirp, f"{inp.stem}*")
        if not chosen:
            raise RuntimeError("Real-ESRGAN did not produce output")

        # ================= CODEFORMER =============
        if face_enhance and face_engine == "codeformer":

            # OLD SETTINGS:
            fidelity = "0.50" if high_detail else "0.40"

            cmd2 = [
                python, str(CODEFORMER_SCRIPT),
                "-i", str(chosen),
                "-o", str(out_dirp),
                "-w", fidelity,
                "-s", "1"
            ]

            _run(cmd2, cwd=str(BASE))

            final_results = out_dirp / "final_results"
            chosen = (
                _find_latest_file(final_results, "*.png")
                or _find_latest_file(final_results, "*.jpg")
                or _find_latest_file(final_results, "*.jpeg")
            )
            if not chosen:
                raise RuntimeError("CodeFormer did not produce output")

        return str(chosen)

    # ================= SWINIR =================
    elif model_name == "swinir":
        swinir_in = out_dirp / "swinir_input"
        ensure_dir(swinir_in)
        tmp_input = swinir_in / inp.name
        shutil.copy(str(inp), str(tmp_input))

        cmd = [
            python, str(SWINIR_SCRIPT),
            "--task", "real_sr",
            "--scale", str(scale),
            "--model_path", str(MODEL_SWINIR),
            "--folder_lq", str(swinir_in)
        ]

        _run(cmd, cwd=str(SWINIR_SCRIPT.parent))

        results_dir = SWINIR_SCRIPT.parent / "results"
        chosen = (
            _find_latest_file(results_dir, "*.png")
            or _find_latest_file(results_dir, "*.jpg")
            or _find_latest_file(results_dir, "*.jpeg")
        )
        if not chosen:
            raise RuntimeError("SwinIR did not produce output")

        final_path = out_dirp / chosen.name
        shutil.copy(str(chosen), str(final_path))
        chosen = final_path

        # CODEFORMER for SwinIR
        if face_enhance and face_engine == "codeformer":
            fidelity = "0.50" if high_detail else "0.40"

            cmd2 = [
                python, str(CODEFORMER_SCRIPT),
                "-i", str(chosen),
                "-o", str(out_dirp),
                "-w", fidelity,
                "-s", "1"
            ]
            _run(cmd2, cwd=str(BASE))

            final_results = out_dirp / "final_results"
            chosen = (
                _find_latest_file(final_results, "*.png")
                or _find_latest_file(final_results, "*.jpg")
                or _find_latest_file(final_results, "*.jpeg")
            )

        return str(chosen)

    else:
        raise ValueError("Unknown model selected")
