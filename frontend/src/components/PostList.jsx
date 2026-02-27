export default function PostList({ title, posts = [] }) {
  return (
    <div className="rounded-xl bg-white p-4 shadow">
      <h3 className="mb-3 font-semibold">{title}</h3>
      <ul className="space-y-2 text-sm">
        {posts.map((post) => (
          <li key={post.id} className="rounded border border-slate-100 p-2">
            <a href={post.link} className="font-medium text-sky-700" target="_blank" rel="noreferrer">
              {post.id}
            </a>
            <p className="line-clamp-2 text-slate-600">{post.text}</p>
          </li>
        ))}
      </ul>
    </div>
  )
}
