"""Scraper service with API-first and Playwright fallback strategy."""

from dataclasses import dataclass


@dataclass
class Post:
    id: str
    text: str
    link: str
    engagement: float


class ScraperService:
    supported_platforms = {
        "instagram",
        "facebook",
        "twitter",
        "x",
        "tiktok",
        "youtube",
        "linkedin",
        "naukri",
        "public blogs",
    }

    async def fetch_by_platform(self, platform: str, account_id: str) -> list[Post]:
        """Use official APIs if possible, fallback to browser automation.

        This demo returns deterministic synthetic content to keep local runs stable.
        """
        seed = f"{platform}:{account_id}"
        return self._mock_posts(seed)

    async def fetch_by_link(self, link: str) -> list[Post]:
        return self._mock_posts(link)

    async def fetch_product_reviews(self, product_query: str) -> list[Post]:
        return self._mock_posts(product_query, prefix="review")

    def _mock_posts(self, seed: str, prefix: str = "post") -> list[Post]:
        return [
            Post(
                id=f"{prefix}-{idx}",
                text=f"{seed} sample text {idx} with mixed reactions from audience",
                link=f"https://example.com/{prefix}/{idx}",
                engagement=1_000 - idx * 75,
            )
            for idx in range(1, 16)
        ]
