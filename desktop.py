import threading
import time
import urllib.request
import webbrowser

import uvicorn
import webview

from app.main import app


APP_URL = "http://127.0.0.1:8000/app"


class Api:
    def open_external(self, url: str):
        webbrowser.open(url)
        return True


def run_server():
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        reload=False,
        log_level="info",
    )


def wait_for_server(url: str, timeout: int = 20) -> bool:
    start = time.time()
    while time.time() - start < timeout:
        try:
            with urllib.request.urlopen(url) as response:
                if response.status == 200:
                    return True
        except Exception:
            time.sleep(0.4)
    return False


if __name__ == "__main__":
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()

    if wait_for_server(APP_URL, timeout=20):
        webview.create_window(
            "Potni stroški",
            APP_URL,
            js_api=Api(),
            width=1200,
            height=900,
        )
    else:
        webview.create_window(
            "Potni stroški - napaka",
            html="""
            <html>
                <body style="font-family: Arial, sans-serif; padding: 24px;">
                    <h2>Napaka pri zagonu aplikacije</h2>
                    <p>Strežnik se ni uspel zagnati.</p>
                </body>
            </html>
            """,
            width=900,
            height=600,
        )

    webview.start(gui="mshtml")