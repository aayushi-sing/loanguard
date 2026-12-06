import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request

from api.schemas import CreditCardRecord, Prediction
from src.models.predict import MODEL_PATH, load_model, predict_default


def create_app(model_path: Path) -> FastAPI:
    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        # Load once per server process and keep model state scoped to the app.
        application.state.model = load_model(model_path) if model_path.is_file() else None
        yield

    application = FastAPI(title="LoanGuard", lifespan=lifespan)

    @application.get("/health")
    def health(request: Request) -> dict[str, bool]:
        return {"model_loaded": request.app.state.model is not None}

    @application.post("/predict", response_model=Prediction)
    def predict(record: CreditCardRecord, request: Request) -> Prediction:
        model = request.app.state.model
        if model is None:
            raise HTTPException(status_code=503, detail="Model unavailable")
        try:
            label, probability = predict_default(model, record.model_dump())
        except (ValueError, OverflowError) as error:
            raise HTTPException(status_code=422, detail="Invalid feature values") from error
        return Prediction(predicted_default=label, default_probability=probability)

    return application


app = create_app(Path(os.environ.get("LOANGUARD_MODEL_PATH", str(MODEL_PATH))))
