# SentimentScope

SentimentScope is a scalable full-stack web application that analyzes social profiles, direct web links, and product review sentiment.

## Architecture

- **Frontend**: React + TailwindCSS + Recharts for scorecards, pie charts, bar charts, and post lists.
- **Backend**: FastAPI with modular services for scraping, AI scoring, persistence, and compliance checks.
- **AI Layer**:
  - Sentiment scoring (transformer-ready pipeline design)
  - Toxicity scoring
  - Topic classification
  - Controversy score (std. deviation driven)
  - Reputation risk score:
    - `Toxicity*0.3 + Controversy*0.3 + Negative Sentiment*0.2 + Political/Religious sensitivity*0.2`
- **Data Stores**:
  - PostgreSQL for persisted analysis
  - Redis for 10-minute query caching
- **Security**:
  - API rate limiting via `slowapi`
  - robots.txt respect for link crawling
  - GDPR-oriented query hashing for source identities

## API Endpoints

Base URL: `/api/v1`

- `POST /analyze/platform`
  - Payload: `{ "platform": "twitter", "account_id": "openai" }`
- `POST /analyze/link`
  - Payload: `{ "url": "https://example.com/post" }`
- `POST /analyze/product`
  - Payload: `{ "product_query": "iPhone 16" }`

### Response shape

```json
{
  "overall_sentiment": 64.2,
  "toxicity_score": 35.0,
  "controversy_score": 24.1,
  "risk_score": 38.3,
  "category_distribution": {},
  "top_controversial_posts": [],
  "top_positive_posts": [],
  "top_negative_posts": [],
  "product_analysis": {}
}
```

## Local Development

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Docker deployment

```bash
docker compose up --build
```

Works for AWS/GCP container services with minimal adaptation.
