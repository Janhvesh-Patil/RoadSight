from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.services.model_service import load_model

from app.api.routes import router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Application startup
    app.state.model = load_model()
    print("RoadSight YOLO model loaded successfully.")

    yield

    # Application shutdown
    del app.state.model
    print("RoadSight ML service shutting down.")


app = FastAPI(
    title="RoadSight ML Inference Service",
    description="Road damage detection API powered by YOLOv8.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(router)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "RoadSight ML Inference Service"
    }
