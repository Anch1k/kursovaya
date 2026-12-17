"""Download the reference checkpoint separately from local training results."""
import hashlib
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

URL = "https://raw.githubusercontent.com/kkayleIT/ruble-money-recognition/main/models/resnet18_best.pth"
SHA256 = "0b962b2fa371f90f39068483b48c18e88c8996669193022f03dd5fa0c1b1d56b"
MODELS = Path(__file__).resolve().parent / "models"


def main():
    if (MODELS / "resnet18_best.pth").is_file():
        print("Используется локальная модель ResNet-18.")
        return
    target = MODELS / "demo_resnet18.pth"
    if target.is_file() and hashlib.sha256(target.read_bytes()).hexdigest() == SHA256:
        return
    MODELS.mkdir(exist_ok=True)
    print("Загрузка демо-модели из GitHub (43 МиБ)...")
    with NamedTemporaryFile(dir=MODELS, delete=False) as out:
        temp = Path(out.name)
    try:
        digest = hashlib.sha256()
        with urlopen(URL, timeout=90) as response, temp.open("wb") as stream:
            while chunk := response.read(1024 * 1024):
                digest.update(chunk)
                stream.write(chunk)
        if digest.hexdigest() != SHA256:
            raise SystemExit("Контрольная сумма демо-модели не совпала. Загрузка отменена.")
        temp.replace(target)
    finally:
        temp.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
