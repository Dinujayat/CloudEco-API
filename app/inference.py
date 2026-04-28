import base64
import hashlib
import cv2
import numpy as np
from ultralytics import YOLO
from app.cache import get_cached_prediction, add_prediction_to_cache

# path to the model 
MODEL_PATH = "models/fire_m.pt"

# optimum detection settings (taken from the provided model folder py file).
CONF_THRESHOLD = 0.20
IOU_THRESHOLD = 0.50


# loading the model once (once initally)
model = YOLO(MODEL_PATH)

# runs a dummy inference to load the model into memory and optimize it for faster predictions.
def warmup_model() -> None:    
    dummy_image = np.zeros((640, 640, 3), dtype=np.uint8)  # black image of the expected input size.
    model.predict(dummy_image, conf=CONF_THRESHOLD, iou=IOU_THRESHOLD, device="cpu", verbose=False)
warmup_model() 



# --------------- utility functions for image encoding and decoding. ---------------------

def decode_base64_image(img: str) -> np.ndarray:
    # reutrns an image as a Numpy array.

    # converts base64 str in to raw bytes.
    image_bytes = base64.b64decode(img)

    # bytes into numpy array 
    img_array = np.frombuffer(image_bytes, np.uint8)

    # numpy array in to opencv image
    image = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Invalid base64 image data")

    return image

def encode_image_to_base64(img: np.ndarray) -> str:
    # Convert image into JPEG bytes
    success, buffer = cv2.imencode(".jpg", img)

    if not success:
        raise ValueError("Could not encode image")

    # Convert JPEG bytes into base64 string
    return base64.b64encode(buffer).decode("utf-8")



# --------------- main inference and prediction functions. ----------------------------

def image_prediction(uuid: str,img: str) -> dict:

    #  check in cashe mem first.
    cache_key = get_cache_key(uuid, img)
    cached_result = get_cached_prediction(cache_key)
    if cached_result is not None:
        return cached_result

    # if not found in cache mem.
    result = run_model(img)
    detections = []
    boxes = []
    for box in result.boxes:
        class_id = int(box.cls.item())
        label = result.names[class_id]
        confidence = float(box.conf.item())

        x1, y1, x2, y2 = box.xyxy[0].tolist()

        detections.append(label)
        boxes.append({
            "label": label,
            "x": int(x1),
            "y": int(y1),
            "width": int(x2 - x1),
            "height": int(y2 - y1),
            "probability": confidence,
        })
    speed = result.speed
    prediction = {
        "count": len(detections),
        "detections": detections,
        "boxes": boxes,
        "preprocess_speed_ms": float(speed.get("preprocess", 0.0)),
        "inference_speed_ms": float(speed.get("inference", 0.0)),
        "postprocess_speed_ms": float(speed.get("postprocess", 0.0)),
    }
    add_prediction_to_cache(cache_key, prediction)
    return prediction



# --------------- image annotation functions to draw the bounding boxes on the image based on the prediction results. ---------------------

def annotate_image(uuid:str, img: str) -> str:
    # check in cashe mem first.
    cashe_key = get_cache_key(uuid, img)
    cached_result = get_cached_prediction(cashe_key)

    # if not found in cache mem, run the model and get the prediction results.
    if cached_result is None:
        cached_result = image_prediction(uuid, img)

    # since the cached result does not contain the image data, we need to decode the image again to draw the boxes on it.
    image = decode_base64_image(img)
    annotated_image = draw_boxes_on_image(image, cached_result)

    return encode_image_to_base64(annotated_image)

def draw_boxes_on_image(image: np.ndarray, prediction: dict) -> np.ndarray:
    # draws the bounding boxes on the image based on the prediction results.
    for box in prediction["boxes"]:
        x = box["x"]
        y = box["y"]
        width = box["width"]
        height = box["height"]
        confidence = box["probability"]
        label = box["label"]
        
        # Draw the bounding box
        cv2.rectangle(image, (x, y), (x + width, y + height), (0, 0, 255), 2)

        # Add label and confidence
        text = f"{label}: {confidence:.2f}"
        cv2.putText(
            image, 
            text, 
            (x, max(y - 10,20)), 
            cv2.FONT_HERSHEY_SIMPLEX, 
            0.6, (0, 0, 255), 2)
    return image



# --------------- model inference and prediction functions. ---------------------

def run_model(img: str):
    # decodes the base64 image, runs the model prediction and returns the results.
    image = decode_base64_image(img)
    results = model.predict(
        image,
        conf=CONF_THRESHOLD,
        iou=IOU_THRESHOLD,
        device="cpu",
        verbose=False,
    )
    return results[0]



# --------------- caching utility functions. ------------------------------------

def get_cache_key(uuid: str,img: str) -> str:
    # uuid and a hash of the image content to create a unique cache key for each request.
    image_hash = hashlib.sha256(img.encode("utf-8")).hexdigest()
    return f"{uuid}:{image_hash}"
