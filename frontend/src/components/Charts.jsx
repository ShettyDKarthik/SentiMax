import {
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  BarChart,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  Bar,
} from 'recharts'

const COLORS = ['#22c55e', '#facc15', '#ef4444', '#0ea5e9', '#a855f7', '#14b8a6']

export function SentimentPie({ sentimentPie }) {
  const data = Object.entries(sentimentPie || {}).map(([name, value]) => ({ name, value }))
  return (
    <div className="h-64 rounded-xl bg-white p-4 shadow">
      <h3 className="mb-2 font-semibold">Sentiment Pie</h3>
      <ResponsiveContainer width="100%" height="90%">
        <PieChart>
          <Pie data={data} dataKey="value" nameKey="name" outerRadius={90}>
            {data.map((entry, index) => (
              <Cell key={entry.name} fill={COLORS[index % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip />
        </PieChart>
      </ResponsiveContainer>
    </div>
  )
}

export function CategoryBar({ categoryDistribution }) {
  const data = Object.entries(categoryDistribution || {}).map(([name, value]) => ({ name, value }))
  return (
    <div className="h-64 rounded-xl bg-white p-4 shadow">
      <h3 className="mb-2 font-semibold">Category Distribution</h3>
      <ResponsiveContainer width="100%" height="90%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="name" hide />
          <YAxis />
          <Tooltip />
          <Bar dataKey="value" fill="#0ea5e9" radius={[6, 6, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
