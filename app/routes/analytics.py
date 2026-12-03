import structlog
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_session
from app.models import AnalyticsResponse
from app.repositories.analytics_repository import AnalyticsRepository

router = APIRouter(prefix="/analytics", tags=["analytics"])
logger = structlog.get_logger(__name__)


@router.get("/devices", response_model=AnalyticsResponse)
def get_devices_analytics(
    session: Session = Depends(get_session),
) -> AnalyticsResponse:
    logger.info("analytics_devices_requested")
    repository = AnalyticsRepository(session)
    return repository.get_analytics()
