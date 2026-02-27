import { useState } from 'react'

import { CategoryBar, SentimentPie } from './components/Charts'
import PostList from './components/PostList'
import { analyzeLink, analyzePlatform, analyzeProduct } from './services/api'

const platforms = ['Instagram', 'Facebook', 'Twitter', 'TikTok', 'YouTube', 'LinkedIn', 'Naukri', 'Public Blogs']

function Metric({ label, value }) {
  return (
    <div className="rounded-xl bg-white p-4 shadow">
      <p className="text-xs uppercase text-slate-500">{label}</p>
      <p className="text-2xl font-bold text-slate-900">{value?.toFixed?.(2) ?? '--'}</p>
    </div>
  )
}

export default function App() {
  const [platform, setPlatform] = useState('Twitter')
  const [accountId, setAccountId] = useState('')
  const [url, setUrl] = useState('')
  const [productQuery, setProductQuery] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const run = async (fn) => {
    setLoading(true)
    setError('')
    try {
      const data = await fn()
      setResult(data)
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to analyze input')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-100 p-6">
      <div className="mx-auto max-w-6xl space-y-6">
        <header className="rounded-2xl bg-white p-6 shadow">
          <h1 className="text-3xl font-bold text-slate-900">SentimentScope</h1>
          <p className="text-slate-600">Analyze social profiles, links, and products with AI-powered risk scoring.</p>
        </header>

        <section className="grid gap-4 md:grid-cols-3">
          <div className="rounded-xl bg-white p-4 shadow space-y-2">
            <h2 className="font-semibold">Platform + Account ID</h2>
            <select className="w-full rounded border p-2" value={platform} onChange={(e) => setPlatform(e.target.value)}>
              {platforms.map((p) => <option key={p}>{p}</option>)}
            </select>
            <input className="w-full rounded border p-2" placeholder="Enter account id" value={accountId} onChange={(e) => setAccountId(e.target.value)} />
            <button className="w-full rounded bg-sky-600 p-2 text-white" onClick={() => run(() => analyzePlatform(platform.toLowerCase(), accountId))}>Analyze Account</button>
          </div>

          <div className="rounded-xl bg-white p-4 shadow space-y-2">
            <h2 className="font-semibold">Analyze Direct Weblink</h2>
            <input className="w-full rounded border p-2" placeholder="https://" value={url} onChange={(e) => setUrl(e.target.value)} />
            <button className="w-full rounded bg-sky-600 p-2 text-white" onClick={() => run(() => analyzeLink(url))}>Analyze Link</button>
          </div>

          <div className="rounded-xl bg-white p-4 shadow space-y-2">
            <h2 className="font-semibold">Analyze Product</h2>
            <input className="w-full rounded border p-2" placeholder="Product name or URL" value={productQuery} onChange={(e) => setProductQuery(e.target.value)} />
            <button className="w-full rounded bg-sky-600 p-2 text-white" onClick={() => run(() => analyzeProduct(productQuery))}>Analyze Product</button>
          </div>
        </section>

        {loading && <p>Analyzing…</p>}
        {error && <p className="text-red-500">{error}</p>}

        {result && (
          <>
            <section className="grid gap-4 md:grid-cols-4">
              <Metric label="Overall Sentiment" value={result.overall_sentiment} />
              <Metric label="Risk Score" value={result.risk_score} />
              <Metric label="Controversy Score" value={result.controversy_score} />
              <Metric label="Toxicity Score" value={result.toxicity_score} />
            </section>

            <section className="grid gap-4 md:grid-cols-2">
              <SentimentPie sentimentPie={result.sentiment_pie} />
              <CategoryBar categoryDistribution={result.category_distribution} />
            </section>

            <section className="grid gap-4 md:grid-cols-3">
              <PostList title="Top 5 Most Controversial Posts" posts={result.top_controversial_posts} />
              <PostList title="Top 5 Most Positive Posts" posts={result.top_positive_posts} />
              <PostList title="Top 5 Most Negative Posts" posts={result.top_negative_posts} />
            </section>
          </>
        )}
      </div>
    </div>
  )
}
