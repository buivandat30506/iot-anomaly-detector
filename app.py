from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlsplit

from detector import Detector, parse_reading

PORT = 8011
TITLE = "Kiểm tra dữ liệu cảm biến"
TAG = "IOT  /  ISOLATION FOREST"
INTRO = "Nhập một lần đo để so sánh với các mẫu mô phỏng trong phòng."
LABEL = "Nhiệt độ (°C), độ ẩm (%), khoảng cách (cm)"
EXAMPLES = ["27, 65, 80", "41, 40, 150", "25, 67, 85"]
ACTION = "Kiểm tra"
ACCENT = "#10665e"
NOTE = "Dữ liệu mô phỏng. Điểm bất thường không phải xác suất."
detector = Detector()


def result(text):
    try:
        values = parse_reading(text)
    except ValueError:
        return "<section>Nhập 3 số theo mẫu 27, 65, 80. Kiểm tra dải đo trong README.</section>"
    score = detector.scores([values])[0]
    label = "Có dấu hiệu bất thường" if score > detector.threshold else "Trong vùng bình thường"
    return (f"<section><b>{label}</b><br>Điểm {score:.4f}"
            f" · Ngưỡng {detector.threshold:.4f}</section>")


def page(text):
    choices = "".join(
        f'<a href="?{urlencode({"q": x})}">{escape(x)}</a>' for x in EXAMPLES
    )
    return f"""<!doctype html>
<html lang="vi"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE}</title>
<style>
* {{box-sizing:border-box}}
body {{margin:0;background:#f2f6fa;color:#142c45;font:16px/1.55 system-ui}}
main {{max-width:680px;margin:9vh auto;padding:28px}}
h1 {{line-height:1.2;letter-spacing:-.04em;margin:12px 0;font-size:clamp(28px,5vw,38px)}}
small {{color:{ACCENT};font-weight:700;letter-spacing:.1em}}
form,section {{background:white;padding:22px;border:1px solid #d6e0ea;border-radius:16px;margin:20px 0}}
label,b {{font-weight:650}}
input,button {{font:inherit;border-radius:8px;padding:11px 14px;width:100%}}
input {{margin:10px 0;border:1px solid #a8bdcc}}
button {{cursor:pointer;background:{ACCENT};color:white;border:0;font-weight:600}}
a {{display:inline-block;color:{ACCENT};margin:4px 10px 0 0}}
section {{border-left:4px solid {ACCENT}}}
p {{color:#455e74}} footer {{font-size:14px;color:#526779}}
</style>
<main><small>{TAG}</small><h1>{TITLE}</h1><p>{INTRO}</p>
<form><label for="q">{LABEL}</label>
<input name="q" id="q" value="{escape(text)}" placeholder="{EXAMPLES[0]}" maxlength="250" required>
<button>{ACTION}</button></form>
<div>Thử nhanh &nbsp; {choices}</div>
{result(text) if text else ""}
<footer>{NOTE}</footer></main></html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/":
            self.send_error(404)
            return
        query = parse_qs(url.query).get("q", [""])[0].strip()[:250]
        body = page(query).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print(f"Mở http://127.0.0.1:{PORT}  |  Nhấn Ctrl+C để dừng.")
    with HTTPServer(("127.0.0.1", PORT), Handler) as server:
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
