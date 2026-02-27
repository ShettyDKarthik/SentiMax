"""Security, compliance, and request hygiene helpers."""

import hashlib
from urllib.parse import urlparse

import httpx


def hash_identifier(raw_value: str) -> str:
    return hashlib.sha256(raw_value.encode("utf-8")).hexdigest()


async def respects_robots(target_url: str) -> bool:
    parsed = urlparse(target_url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            response = await client.get(robots_url)
            if response.status_code >= 400:
                return True
            return "Disallow: /" not in response.text
    except httpx.HTTPError:
        return True
