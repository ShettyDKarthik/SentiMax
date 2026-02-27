import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1',
})

export async function analyzePlatform(platform, accountId) {
  const { data } = await api.post('/analyze/platform', {
    platform,
    account_id: accountId,
  })
  return data
}

export async function analyzeLink(url) {
  const { data } = await api.post('/analyze/link', { url })
  return data
}

export async function analyzeProduct(productQuery) {
  const { data } = await api.post('/analyze/product', {
    product_query: productQuery,
  })
  return data
}
