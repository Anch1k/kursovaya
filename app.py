"""Локальный сайт для распознавания номинала по фотографии."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import argparse
import base64
import ipaddress
import json
import secrets
import socket
from threading import Lock
from time import perf_counter

import qrcode
from pillow_heif import register_heif_opener
from pathlib import Path
import webbrowser
from io import BytesIO

import torch
from PIL import Image, ImageOps, UnidentifiedImageError
from torch import nn
from torchvision import models, transforms


ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
CHECKPOINT = ROOT / "models" / "resnet18_best.pth"
DEMO = ROOT / "models" / "demo_resnet18.pth"
CNN = ROOT / "models" / "local_cnn_best.pth"
SEVEN = ROOT / "models" / "seven"
if all((SEVEN / f.name).is_file() for f in (CNN, CHECKPOINT)):
    CNN, CHECKPOINT = SEVEN / CNN.name, SEVEN / CHECKPOINT.name
TOKEN = secrets.token_urlsafe(18)
INFERENCE = Lock()
register_heif_opener()
HOST = "127.0.0.1"
PORT = 8765
MAX_UPLOAD_BYTES = 16 * 1024 * 1024
MIN_CONFIDENCE = 0.70
LABELS = {
    "coin_1": "Монета 1 ₽", "coin_2": "Монета 2 ₽", "coin_5": "Монета 5 ₽", "coin_10": "Монета 10 ₽",
    "note_50": "Банкнота 50 ₽", "note_100": "Банкнота 100 ₽", "note_200": "Банкнота 200 ₽",
    "note_500": "Банкнота 500 ₽", "note_1000": "Банкнота 1000 ₽", "note_2000": "Банкнота 2000 ₽", "note_5000": "Банкнота 5000 ₽",
}
MEAN = (0.485, 0.456, 0.406)
STD = (0.229, 0.224, 0.225)


def load_model(path):
    checkpoint = torch.load(path, map_location="cpu", weights_only=True)
    classes = checkpoint["classes"]
    if path == CNN:
        from train import SmallCNN
        model = SmallCNN(len(classes))
    else:
        model = models.resnet18(weights=None)
        model.fc = nn.Linear(model.fc.in_features, len(classes))
    model.load_state_dict(checkpoint["state_dict"])
    model.eval()
    image_size = int(checkpoint.get("image_size", 160))
    preprocess = transforms.Compose([
        transforms.Resize((image_size, image_size)),
        transforms.ToTensor(),
        transforms.Normalize(MEAN, STD),
    ])
    return model, classes, preprocess


torch.set_num_threads(min(torch.get_num_threads(), 4))
NETWORKS = {}
if CNN.is_file():
    NETWORKS["CNN"] = load_model(CNN)
if CHECKPOINT.is_file():
    NETWORKS["ResNet-18"] = load_model(CHECKPOINT)
DEMO_MODE = not NETWORKS
if DEMO_MODE:
    if not DEMO.is_file():
        raise SystemExit("Запустите train_local.bat или python download_demo.py")
    NETWORKS["ResNet-18"] = load_model(DEMO)


def classify(data: bytes) -> dict:
    try:
        with Image.open(BytesIO(data)) as opened:
            if opened.format not in {"JPEG", "PNG", "WEBP", "BMP", "HEIF"}:
                raise ValueError("Загрузите фотографию в формате JPG, PNG или WebP.")
            if opened.width * opened.height > 50_000_000:
                raise ValueError("Изображение слишком большое. Уменьшите его и попробуйте снова.")
            image = ImageOps.exif_transpose(opened).convert("RGB")
            if min(image.size) < 32:
                raise ValueError("Слишком маленькое изображение. Нужна сторона не менее 32 пикселей.")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise ValueError("Не получилось открыть файл как фотографию. Попробуйте JPG, PNG или WebP.") from error

    predictions = [predict(name, image) for name in NETWORKS]
    # Keep the primary prediction for older clients.
    result = {**predictions[-1], "demo": DEMO_MODE, "predictions": predictions}
    if opened.format == "HEIF":
        image.thumbnail((600, 600))
        preview = BytesIO()
        image.save(preview, format="JPEG")
        result["preview"] = base64.b64encode(preview.getvalue()).decode()
    return result


@torch.inference_mode()
def predict(name, image):
    model, classes, preprocess = NETWORKS[name]
    start = perf_counter()
    values = torch.softmax(model(preprocess(image).unsqueeze(0)), dim=1)[0].tolist()
    ms = round((perf_counter() - start) * 1000, 1)
    ranked = sorted(
        ({"class": name, "label": LABELS.get(name, name), "score": float(score)} for name, score in zip(classes, values)),
        key=lambda item: item["score"], reverse=True,
    )
    return {
        "model": name, "ms": ms,
        "label": ranked[0]["label"],
        "score": ranked[0]["score"],
        "uncertain": ranked[0]["score"] < MIN_CONFIDENCE,
        "scores": ranked,
    }


def addresses():
    candidates = []
    # Route lookup only. UDP connect sends no photo or packet.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        try:
            sock.connect(("192.0.2.1", 80))
            candidates.append(sock.getsockname()[0])
        except OSError:
            pass
    try:
        candidates.extend(socket.gethostbyname_ex(socket.gethostname())[2])
    except OSError:
        pass
    networks = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")]
    return [ip for ip in dict.fromkeys(candidates) if any(ipaddress.ip_address(ip) in n for n in networks)]


class SiteHandler(BaseHTTPRequestHandler):
    timeout = 30

    def desktop(self):
        return self.client_address[0] == HOST and self.headers.get("Host") in {
            f"{HOST}:{PORT}", f"localhost:{PORT}"
        }

    def send_bytes(self, status: int, data: bytes, content_type: str):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/api/phones" and self.desktop():
            entries = []
            if self.server.server_address[0] == "0.0.0.0":
                for ip in addresses():
                    url = f"http://{ip}:{PORT}/#{TOKEN}"
                    buf = BytesIO()
                    qrcode.make(url).save(buf, format="PNG")
                    entries.append({"ip": ip, "qr": base64.b64encode(buf.getvalue()).decode()})
            self.send_bytes(200, json.dumps(entries).encode(), "application/json")
            return
        files = {
            "/": (SITE / "index.html", "text/html; charset=utf-8"),
            "/style.css": (SITE / "style.css", "text/css; charset=utf-8"),
            "/app.js": (SITE / "app.js", "text/javascript; charset=utf-8"),
        }
        item = files.get(self.path)
        if item is None:
            self.send_error(404)
            return
        path, content_type = item
        try:
            body = path.read_bytes()
            if self.path == "/":
                labels = set.intersection(*(set(classes) for _, classes, _ in NETWORKS.values()))
                amounts = sorted({int(k.split("_")[-1]) for k in labels if k in LABELS})
                chips = "".join(f"<span>{n} ₽</span>" for n in amounts)
                body = body.replace(b"<!--DENOMINATIONS-->", chips.encode())
            self.send_bytes(200, body, content_type)
        except OSError:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/api/classify":
            self.send_error(404)
            return
        try:
            if not self.desktop() and not secrets.compare_digest(
                self.headers.get("X-Phone-Key", "").encode(), TOKEN.encode()
            ):
                raise ValueError("Откройте свежий QR-код на ноутбуке и отсканируйте его.")
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0:
                raise ValueError("Сначала выберите фотографию.")
            if length > MAX_UPLOAD_BYTES:
                raise ValueError("Файл больше 16 МБ. Уменьшите изображение и загрузите снова.")
            data = self.rfile.read(length)
            with INFERENCE:
                result = classify(data)
            body = json.dumps(result, ensure_ascii=False).encode("utf-8")
            self.send_bytes(200, body, "application/json; charset=utf-8")
        except ValueError as error:
            body = json.dumps({"error": str(error)}, ensure_ascii=False).encode("utf-8")
            self.send_bytes(422, body, "application/json; charset=utf-8")

    def log_message(self, format, *args):
        print(f"[{self.log_date_time_string()}] {format % args}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lan", action="store_true", help="Разрешить доступ по QR в локальной сети")
    args = parser.parse_args()
    server = ThreadingHTTPServer(("0.0.0.0" if args.lan else HOST, PORT), SiteHandler)
    address = f"http://{HOST}:{PORT}"
    print(f"Сайт запущен: {address}")
    print("Оставьте это окно открытым. Для остановки нажмите Ctrl+C.")
    webbrowser.open(address)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nСайт остановлен.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
