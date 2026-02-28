import os
import sys
import threading
import time
import urllib.request
import webbrowser
import traceback

import uvicorn
from app.main import app

PORT = 8010
APP_URL = f"http://127.0.0.1:{PORT}/app"


def log(msg: str):
    try:
        base = os.environ.get("LOCALAPPDATA", os.getcwd())
        log_dir = os.path.join(base, "PotniStroski")
        os.makedirs(log_dir, exist_ok=True)
        with open(os.path.join(log_dir, "app.log"), "a", encoding="utf-8") as f:
            f.write(msg + "\n")
    except Exception:
        pass


def run_server():
    try:
        config = uvicorn.Config(
            app,
            host="127.0.0.1",
            port=PORT,
            reload=False,
            log_level="warning",
            log_config=None,   # <-- IMPORTANT for --windowed builds
            access_log=False,
        )
        server = uvicorn.Server(config)
        server.run()
    except Exception:
        log("SERVER ERROR:\n" + traceback.format_exc())


def wait_for_server(url: str, timeout: int = 25) -> bool:
    start = time.time()
    while time.time() - start < timeout:
        try:
            with urllib.request.urlopen(url) as r:
                return r.status == 200
        except Exception:
            time.sleep(0.4)
    return False


if __name__ == "__main__":
    try:
        log("=== START ===")
        log(f"sys.executable={sys.executable}")
        log(f"url={APP_URL}")

        t = threading.Thread(target=run_server, daemon=True)
        t.start()

        if wait_for_server(APP_URL, timeout=25):
            log("server ready -> opening browser")
            webbrowser.open(APP_URL)
            # keep alive
            while True:
                time.sleep(1)
        else:
            log("server did not start in time")
    except Exception:
        log("FATAL:\n" + traceback.format_exc())