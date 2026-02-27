"""Pydantic schemas for API requests and response payloads."""

from pydantic import BaseModel, Field, HttpUrl


class PlatformAccountRequest(BaseModel):
    platform: str = Field(..., examples=["twitter", "instagram"])
    account_id: str = Field(..., min_length=2, max_length=200)


class LinkRequest(BaseModel):
    url: HttpUrl


class ProductRequest(BaseModel):
    product_query: str = Field(..., min_length=2, max_length=400)


class PostInsight(BaseModel):
    id: str
    text: str
    link: str
    sentiment_score: float
    toxicity_score: float
    controversy_score: float


class SentimentResponse(BaseModel):
    overall_sentiment: float
    toxicity_score: float
    controversy_score: float
    risk_score: float
    category_distribution: dict[str, float]
    sentiment_pie: dict[str, float]
    top_controversial_posts: list[PostInsight]
    top_positive_posts: list[PostInsight]
    top_negative_posts: list[PostInsight]
    product_analysis: dict
