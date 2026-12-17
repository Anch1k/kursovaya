"""Check the running local site without uploading anything to an external server."""
from io import BytesIO
import json
from urllib.error import HTTPError
from urllib.request import urlopen

from PIL import Image

BASE = "http://127.0.0.1:8765"
for path in ("/", "/style.css", "/app.js"):
    with urlopen(BASE + path, timeout=10) as response:
        assert response.status == 200 and response.read()

image = BytesIO()
Image.new("RGB", (224, 224), "grey").save(image, "PNG")
with urlopen(BASE + "/api/classify", data=image.getvalue(), timeout=30) as response:
    result = json.load(response)
assert result["predictions"]
for prediction in result["predictions"]:
    assert prediction["model"] in ("CNN", "ResNet-18")
    assert prediction["ms"] >= 0
    assert prediction["label"] == prediction["scores"][0]["label"]
    assert abs(sum(item["score"] for item in prediction["scores"]) - 1) < 1e-5
scores = result["scores"]
assert scores and abs(sum(item["score"] for item in scores) - 1) < 1e-5
assert result["label"] == scores[0]["label"]
try:
    urlopen(BASE + "/api/classify", data=b"bad", timeout=10)
except HTTPError as error:
    assert error.code == 422 and json.load(error)["error"]
else:
    raise AssertionError("Invalid image accepted")
print("OK", "demo" if result["demo"] else "local", sorted(row["class"] for row in scores))
