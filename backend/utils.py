# backend/utils.py
import sys
import os
import socket
from pathlib import Path
from typing import Optional

def python_executable() -> str:
    """
    Return the path to the Python interpreter to use for subprocesses.
    Defaults to current interpreter (sys.executable).
    """
    return sys.executable or "python"

def ensure_dir(path):
    """
    Ensure a directory exists. Accepts Path or str.
    Returns the Path object.
    """
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p

def is_windows() -> bool:
    return os.name == "nt"

def get_local_ip(family=socket.AF_INET) -> Optional[str]:
    """
    Return a LAN-accessible IPv4 address for the current host (best-effort).
    Returns None if it can't be determined.
    """
    try:
        # This doesn't actually send packets, it only determines a routable IP.
        s = socket.socket(family, socket.SOCK_DGRAM)
        # Connect to an external address (Google public DNS) — doesn't transmit.
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        # fallback: try gethostbyname
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return None
