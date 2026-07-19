from fastapi import APIRouter

from app.api.routes.exports import router as exports_router
from app.api.routes.projects import router as projects_router
from app.api.routes.results import router as results_router
from app.api.routes.uploads import router as uploads_router
from app.api.routes.workflows import router as workflows_router

api_router = APIRouter()
api_router.include_router(projects_router, prefix="/projects", tags=["projects"])
api_router.include_router(uploads_router, prefix="/projects", tags=["uploads"])
api_router.include_router(workflows_router, tags=["workflows"])
api_router.include_router(results_router, tags=["results"])
api_router.include_router(exports_router, tags=["exports"])

