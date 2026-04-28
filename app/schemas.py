from pydantic import BaseModel  # lets us define structured data models (classes). 
from typing import List 

# FastAPI uses these to validate incoming requests and format the responses.

# how the request should look like.
class ImgRequest(BaseModel):
    uuid: str  # unique identifier for the request - used to match with response.
    image: str  # encoded image string (base64)

# structure of the box model.
class Box(BaseModel):
    label: str  # detected class name ("fire", "smoke")
    # x and y cordinated of the left - top bounding box.
    x: int
    y: int 

    width: int
    height: int
    probability: float  # confidence score of detection, 0...1

# how the predicttion response should look like.
class PredictedResponse(BaseModel):
    uuid: str
    count: int  # detected obj count.
    detections: List[str]  # detected class names ("fire", "smoke")
    boxes: List[Box]
    # Time taken for preprocessing, inferencing and post processing.
    preprocess_speed_ms: float
    inference_speed_ms: float
    postprocess_speed_ms: float

# response containing the images with the bounding boxes.
class AnnotatedResponse(BaseModel):
    uuid: str
    image: str 