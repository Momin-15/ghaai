from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .core.config import settings
from .routers import auth, catalogue, dashboard, export, fields, identify, observations, photos, treatments

app = FastAPI(title="Weed Record Manager API", version="1.0.0")

app.include_router(auth.router)
app.include_router(fields.router)
app.include_router(photos.router)
app.include_router(observations.router)
app.include_router(catalogue.router)
app.include_router(treatments.router)
app.include_router(dashboard.router)
app.include_router(export.router)
app.include_router(identify.router)

app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")


@app.get("/health")
def health():
    return {"status": "ok"}
