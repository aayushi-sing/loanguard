import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.schemas import CreditCardRecord, Prediction
from src.models.predict import MODEL_PATH, load_model_artifacts, predict_one

FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"

DISCLAIMER = (
    "Portfolio demo on credit card default data. Not for real lending decisions. "
    "The threshold reflects an assumed 5:1 cost of a missed default versus a false alert "
    "in this experiment, not a universal risk boundary."
)


def create_app(artifact_dir: Path) -> FastAPI:
    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        # Keep artifacts scoped to this app, loaded once before serving requests.
        try:
            artifacts = load_model_artifacts(artifact_dir)
        except FileNotFoundError:
            artifacts = None
        if artifacts is not None and tuple(artifacts[0].feature_names_in_) != tuple(CreditCardRecord.model_fields):
            raise ValueError("The fitted model inputs do not match the API request schema.")
        application.state.artifacts = artifacts
        yield

    application = FastAPI(title="LoanGuard", lifespan=lifespan)

    application.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

    @application.get("/", include_in_schema=False)
    def frontend() -> FileResponse:
        return FileResponse(FRONTEND_DIR / "index.html", media_type="text/html")

    @application.get("/health")
    def health(request: Request) -> dict[str, bool | float | None]:
        artifacts = request.app.state.artifacts
        return {
            "model_loaded": artifacts is not None,
            "threshold": artifacts[1] if artifacts is not None else None,
        }

    @application.post("/predict", response_model=Prediction)
    def predict(record: CreditCardRecord, request: Request) -> Prediction:
        artifacts = request.app.state.artifacts
        if artifacts is None:
            raise HTTPException(status_code=503, detail="Model artifacts unavailable")
        model, threshold = artifacts
        try:
            result = predict_one(model, threshold, record.model_dump())
        except (ValueError, OverflowError) as error:
            raise HTTPException(status_code=422, detail="Invalid feature values") from error
        return Prediction(**result, disclaimer=DISCLAIMER)

    return application


app = create_app(Path(os.environ.get("LOANGUARD_ARTIFACT_DIR", str(MODEL_PATH.parent))))
