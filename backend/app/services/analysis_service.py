"""High-level orchestration for scraping, AI processing, caching, and persistence."""

import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import redis_client
from app.models.analysis import AnalysisResult
from app.schemas.analysis import SentimentResponse
from app.services.ai_pipeline import AIPipelineService
from app.services.scraper import ScraperService
from app.utils.security import hash_identifier


class AnalysisService:
    def __init__(self) -> None:
        self.scraper = ScraperService()
        self.ai = AIPipelineService()

    async def analyze_platform(self, db: AsyncSession, platform: str, account_id: str) -> SentimentResponse:
        query_hash = hash_identifier(f"platform:{platform}:{account_id}")
        cached = await self._try_cache(query_hash)
        if cached:
            return SentimentResponse(**cached)

        posts = await self.scraper.fetch_by_platform(platform, account_id)
        response = await self._compute_and_store(db, query_hash, "platform", f"{platform}:{account_id}", posts, False)
        return SentimentResponse(**response)

    async def analyze_link(self, db: AsyncSession, link: str) -> SentimentResponse:
        query_hash = hash_identifier(f"link:{link}")
        cached = await self._try_cache(query_hash)
        if cached:
            return SentimentResponse(**cached)

        posts = await self.scraper.fetch_by_link(link)
        response = await self._compute_and_store(db, query_hash, "link", link, posts, False)
        return SentimentResponse(**response)

    async def analyze_product(self, db: AsyncSession, product_query: str) -> SentimentResponse:
        query_hash = hash_identifier(f"product:{product_query}")
        cached = await self._try_cache(query_hash)
        if cached:
            return SentimentResponse(**cached)

        posts = await self.scraper.fetch_product_reviews(product_query)
        response = await self._compute_and_store(db, query_hash, "product", product_query, posts, True)
        return SentimentResponse(**response)

    async def _compute_and_store(
        self,
        db: AsyncSession,
        query_hash: str,
        source_type: str,
        source_value: str,
        posts,
        include_product_analysis: bool,
    ) -> dict:
        analyzed_posts, aggregate = self.ai.analyze_posts(posts)
        serialized_posts = [
            {
                "id": p.id,
                "text": p.text,
                "link": p.link,
                "sentiment_score": p.sentiment_score,
                "toxicity_score": p.toxicity_score,
                "controversy_score": p.controversy_score,
            }
            for p in analyzed_posts
        ]
        response = {
            **aggregate,
            "top_controversial_posts": sorted(serialized_posts, key=lambda x: x["controversy_score"], reverse=True)[:5],
            "top_positive_posts": sorted(serialized_posts, key=lambda x: x["sentiment_score"], reverse=True)[:5],
            "top_negative_posts": sorted(serialized_posts, key=lambda x: x["sentiment_score"])[:5],
            "product_analysis": self.ai.product_analysis(analyzed_posts) if include_product_analysis else {},
        }

        db.add(
            AnalysisResult(
                query_hash=query_hash,
                source_type=source_type,
                source_value=source_value,
                result_json=response,
            )
        )
        await db.commit()
        await redis_client.setex(query_hash, 60 * 10, json.dumps(response))
        return response

    async def _try_cache(self, query_hash: str) -> dict | None:
        cached = await redis_client.get(query_hash)
        if cached:
            return json.loads(cached)
        return None

    async def find_previous(self, db: AsyncSession, query_hash: str) -> dict | None:
        result = await db.execute(select(AnalysisResult).where(AnalysisResult.query_hash == query_hash))
        found = result.scalar_one_or_none()
        return found.result_json if found else None
