import base64
import uuid
import random
from pathlib import Path
import cv2

from locust import HttpUser, task, constant_throughput


IMAGE_DIR = Path("test_images")


def encode_and_resize_image(image_path: Path) -> str:
    img = cv2.imread(str(image_path))

    if img is None:
        raise ValueError(f"Could not read image: {image_path}")

    img = cv2.resize(img, (416, 416))

    success, buffer = cv2.imencode(".jpg", img)

    if not success:
        raise ValueError(f"Could not encode image: {image_path}")

    return base64.b64encode(buffer).decode("utf-8")


IMAGE_POOL = [
    encode_and_resize_image(path)
    for path in sorted(IMAGE_DIR.glob("*"))
    if path.suffix.lower() in [".jpg", ".jpeg", ".png"]
]


if not IMAGE_POOL:
    raise RuntimeError("No images found in load_tests/test_images")


class CloudEcoUser(HttpUser):
    # 1 task per second per user.
    # Each task sends 2 HTTP requests.
    wait_time = constant_throughput(1)

    def on_start(self):
        self.image_index = 0

    @task
    def send_request_pair(self):
        selected_image = IMAGE_POOL[self.image_index]
        self.image_index = (self.image_index + 1) % len(IMAGE_POOL)

        # New UUID for each request-pair.
        # This prevents old cached results from being reused across pairs.
        request_uuid = str(uuid.uuid4())

        payload = {
            "uuid": request_uuid,
            "image": selected_image
        }

        if random.choice([True, False]):
            self.client.post("/api/predict", json=payload, name="/api/predict")
            self.client.post("/api/annotate", json=payload, name="/api/annotate")
        else:
            self.client.post("/api/annotate", json=payload, name="/api/annotate")
            self.client.post("/api/predict", json=payload, name="/api/predict")