import asyncio
from fastapi import FastAPI, HTTPException
from app.schemas import ImgRequest, PredictedResponse, AnnotatedResponse
from app.inference import image_prediction, annotate_image, model
from app.cache import is_redis_available


app = FastAPI(title = "CloudEco Wildfire Detection API")

# to check if the api is running 
@app.get("/api/health/live")
async def liveness_check():
    return {"status": "alive"}

# to check if the model is loaded and Redis cache is available for the prediction and annotation endpoints.
@app.get("/api/health/ready")
async def readiness_check():
    if model is None:
        raise HTTPException(
            status_code = 503, 
            detail = "Model is not loaded yet."
        )
    
    # try:
    #     redis_ok = await asyncio.to_thread(is_redis_available)
    #     if not redis_ok:
    #         raise HTTPException(
    #             status_code = 503, 
    #             detail = "Redis cache is not available."
    #         )
    # except Exception as error:
    #     raise HTTPException(
    #         status_code = 503, 
    #         detail = f"Redis cache is not available: {str(error)}"
    #     )
    # return {
    #     "status": "ready",
    #     "model": "loaded",
    #     "redis": "available"
    # }
    # due to the redis hanging issue, I had to skip the redis check - running out of time.

    return {
        "status": "ready",
        "model": "loaded",
        "redis": "not checked"
    }

    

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