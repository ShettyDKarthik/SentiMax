"""API routes for sentiment and product analysis."""

from fastapi import APIRouter, Depends, HTTPException, Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import get_db
from app.schemas.analysis import LinkRequest, PlatformAccountRequest, ProductRequest, SentimentResponse
from app.services.analysis_service import AnalysisService
from app.services.scraper import ScraperService
from app.utils.security import respects_robots

router = APIRouter()
service = AnalysisService()
limiter = Limiter(key_func=get_remote_address)


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/analyze/platform", response_model=SentimentResponse)
@limiter.limit(settings.request_rate_limit)
async def analyze_platform(
    request: Request,
    payload: PlatformAccountRequest,
    db: AsyncSession = Depends(get_db),
) -> SentimentResponse:
    platform = payload.platform.lower().strip()
    if platform not in ScraperService.supported_platforms:
        raise HTTPException(status_code=400, detail="Unsupported platform")
    return await service.analyze_platform(db, platform, payload.account_id)


@router.post("/analyze/link", response_model=SentimentResponse)
@limiter.limit(settings.request_rate_limit)
async def analyze_link(
    request: Request,
    payload: LinkRequest,
    db: AsyncSession = Depends(get_db),
) -> SentimentResponse:
    if not await respects_robots(str(payload.url)):
        raise HTTPException(status_code=403, detail="Target robots.txt disallows crawling")
    return await service.analyze_link(db, str(payload.url))


@router.post("/analyze/product", response_model=SentimentResponse)
@limiter.limit(settings.request_rate_limit)
async def analyze_product(
    request: Request,
    payload: ProductRequest,
    db: AsyncSession = Depends(get_db),
) -> SentimentResponse:
    return await service.analyze_product(db, payload.product_query)
