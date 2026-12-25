"""Графический интерфейс в браузере на стандартной библиотеке Python."""
import json
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def build_page(modules: list) -> str:
    """Собирает страницу: по вкладке на каждое задание."""
    tabs, forms = "", ""
    for m in modules:
        extra = "".join(f'<label>{escape(label)}<input name="{name}" value="{value}">'
                        f'</label>' for name, label, value in m.fields)
        tabs += f'<button class="tab" data-key="{m.key}">{escape(m.title)}</button>'
        forms += (f'<form id="{m.key}" hidden>'
                  f'<label>Файл CSV<input type="file" accept=".csv"></label>'
                  f'<label>Окно n<input name="window" value="3"></label>'
                  f'<label>Прогноз N лет<input name="horizon" value="5"></label>'
                  f'<label>С года<input name="first"></label>'
                  f'<label>По год<input name="last"></label>{extra}'
                  f'<button>Рассчитать</button></form>')
    template = Path(__file__).with_name("page.html").read_text(encoding="utf-8")
    return template.replace("{{tabs}}", tabs).replace("{{forms}}", forms)


def make_handler(modules: list):
    by_key = {m.key: m for m in modules}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self._send(build_page(modules))

        def do_POST(self):
            size = int(self.headers.get("Content-Length", 0))
            try:
                request = json.loads(self.rfile.read(size))
                module = by_key[request["module"]]
                self._send(module.run(request["csv"], request["params"]))
            except (ValueError, KeyError) as error:
                self._send(f'<p class="error">Ошибка: {escape(str(error))}</p>')

        def _send(self, html: str):
            body = html.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass                                 # не засорять консоль

    return Handler


def serve(modules: list, port: int = 8000) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", port), make_handler(modules))
