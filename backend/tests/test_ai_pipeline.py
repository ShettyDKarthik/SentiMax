from app.services.ai_pipeline import AIPipelineService
from app.services.scraper import Post


def test_pipeline_scores_range():
    service = AIPipelineService()
    posts = [Post(id="1", text="great", link="http://x", engagement=10)]
    analyzed, aggregate = service.analyze_posts(posts)

    assert len(analyzed) == 1
    assert 0 <= aggregate["overall_sentiment"] <= 100
    assert 0 <= aggregate["risk_score"] <= 100
