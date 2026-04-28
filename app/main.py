import asyncio
from fastapi import FastAPI, HTTPException
from app.schemas import ImgRequest, PredictedResponse, AnnotatedResponse
from app.inference import image_prediction, annotate_image


app = FastAPI(title = "CloudEco Wildfire Detection API")

# to check if the api is running 
@app.get("/api/health")
async def health_check():
    return {"status": "ok"}


# endpoint for getting the predicted results.
@app.post("/api/predict", response_model = PredictedResponse)
async def predict(request: ImgRequest):
    try:
        # hands the inference and prediction processes over to a worker thread - from the thread pool.
        result = await asyncio.to_thread(image_prediction, request.uuid, request.image)
        return {
            "uuid": request.uuid,
            **result 
        }
    except Exception as error:
        raise HTTPException(status_code = 400, detail = str(error))


# endpoitn for getting the annotated image response.
@app.post("/api/annotate", response_model = AnnotatedResponse)
async def annotate(request: ImgRequest):
    try:
        annotated_image = await asyncio.to_thread(annotate_image, request.uuid, request.image)
        return {
            "uuid": request.uuid,
            "image": annotated_image
        }
    except Exception as error:
        raise HTTPException(status_code = 400, detail = str(error))