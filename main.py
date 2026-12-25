"""Точка входа: запускает сервер и открывает браузер."""
import webbrowser

from core.server import serve
from registry import MODULES

PORT = 8000


def main():
    server = serve(MODULES, PORT)
    url = f"http://127.0.0.1:{PORT}"
    print(f"Приложение: {url} (Ctrl+C - выход)")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()


if __name__ == "__main__":
    main()
