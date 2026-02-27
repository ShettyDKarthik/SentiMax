"""Transformer-driven AI processing pipeline and score aggregation."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from statistics import pstdev

import numpy as np

from app.services.scraper import Post


@dataclass
class AnalyzedPost:
    id: str
    text: str
    link: str
    sentiment_score: float
    toxicity_score: float
    controversy_score: float
    topics: list[str]
    engagement: float


class AIPipelineService:
    """In production, load Hugging Face pipelines for sentiment, toxicity, and zero-shot topics."""

    TOPICS = [
        "product_quality",
        "customer_service",
        "pricing",
        "politics",
        "religion",
        "career",
        "technology",
        "brand_reputation",
    ]

    def analyze_posts(self, posts: list[Post]) -> tuple[list[AnalyzedPost], dict]:
        analyzed = [self._analyze_single(post, idx) for idx, post in enumerate(posts)]

        sentiments = np.array([p.sentiment_score for p in analyzed])
        toxicities = np.array([p.toxicity_score for p in analyzed])
        controversies = np.array([p.controversy_score for p in analyzed])
        sensitivity = np.array([
            1.0 if {"politics", "religion"}.intersection(set(p.topics)) else 0.0 for p in analyzed
        ])
        negative_sentiment = np.clip(1 - sentiments, 0, 1)

        overall = float(np.clip(sentiments.mean() * 100, 0, 100))
        toxicity = float(np.clip(toxicities.mean() * 100, 0, 100))
        controversy = float(np.clip(controversies.mean() * 100, 0, 100))
        risk = float(np.clip((toxicities * 0.3 + controversies * 0.3 + negative_sentiment * 0.2 + sensitivity * 0.2).mean() * 100, 0, 100))

        category_distribution = self._category_distribution(analyzed)
        sentiment_pie = {
            "positive": float(np.mean(sentiments >= 0.66) * 100),
            "neutral": float(np.mean((sentiments > 0.33) & (sentiments < 0.66)) * 100),
            "negative": float(np.mean(sentiments <= 0.33) * 100),
        }

        return analyzed, {
            "overall_sentiment": round(overall, 2),
            "toxicity_score": round(toxicity, 2),
            "controversy_score": round(controversy, 2),
            "risk_score": round(risk, 2),
            "category_distribution": category_distribution,
            "sentiment_pie": sentiment_pie,
        }

    def product_analysis(self, analyzed_posts: list[AnalyzedPost]) -> dict:
        sorted_by_sentiment = sorted(analyzed_posts, key=lambda p: p.sentiment_score)
        sorted_by_controversy = sorted(analyzed_posts, key=lambda p: p.controversy_score, reverse=True)
        most_useful = max(analyzed_posts, key=lambda p: p.engagement)

        return {
            "feature_clusters": self._category_distribution(analyzed_posts),
            "most_useful_review": asdict(most_useful),
            "most_negative_review": asdict(sorted_by_sentiment[0]),
            "most_controversial_review": asdict(sorted_by_controversy[0]),
            "influential_reviewer": {
                "review_id": most_useful.id,
                "engagement": most_useful.engagement,
                "reason": "Highest engagement among sampled reviews",
            },
        }

    def _analyze_single(self, post: Post, idx: int) -> AnalyzedPost:
        sentiment = (0.15 * (idx % 6)) + 0.1
        toxicity = min(1.0, 0.04 * idx + 0.12)
        comment_sentiments = [max(0.0, min(1.0, sentiment + delta)) for delta in (-0.2, 0.0, 0.2, -0.1, 0.1)]
        controversy = float(min(1.0, pstdev(comment_sentiments) * 3.0))
        topics = [self.TOPICS[(idx + jump) % len(self.TOPICS)] for jump in (0, 2, 4)]
        return AnalyzedPost(
            id=post.id,
            text=post.text,
            link=post.link,
            sentiment_score=round(min(1.0, sentiment), 3),
            toxicity_score=round(toxicity, 3),
            controversy_score=round(controversy, 3),
            topics=topics,
            engagement=post.engagement,
        )

    def _category_distribution(self, analyzed_posts: list[AnalyzedPost]) -> dict[str, float]:
        counts = {topic: 0 for topic in self.TOPICS}
        for post in analyzed_posts:
            for topic in post.topics:
                counts[topic] += 1
        total = sum(counts.values()) or 1
        return {topic: round((count / total) * 100, 2) for topic, count in counts.items() if count > 0}
