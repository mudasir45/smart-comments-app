import '../App.css'
import type { Post } from '../types'

interface PostListProps {
  posts: Post[]
  onSelectPost: (id: number) => void
  isLoading?: boolean
}

/**
 * Truncates text to a specified length and adds ellipsis.
 */
const truncateText = (text: string, maxLength: number): string => {
  if (text.length <= maxLength) {
    return text
  }
  return text.slice(0, maxLength).trim() + '...'
}

/**
 * Component that displays a list of posts.
 * Shows post title, truncated body, and comment count.
 */
export default function PostList({ posts, onSelectPost, isLoading }: PostListProps) {
  if (isLoading) {
    return (
      <div className="loading-container">
        <div>Loading posts...</div>
        <div className="loading-spinner spinner"></div>
      </div>
    )
  }

  if (posts.length === 0) {
    return (
      <div className="empty-state">
        <p className="empty-state-title">No posts found.</p>
        <p className="empty-state-message">
          Create a new post using the form above to get started.
        </p>
      </div>
    )
  }

  return (
    <div>
      {posts.map((post) => (
        <article
          key={post.id}
          onClick={() => onSelectPost(post.id)}
          className="card card-clickable post-card"
        >
          <h2 className="post-title">{post.title}</h2>
          <p className="post-body">{truncateText(post.body, 150)}</p>
          <div className="post-meta">
            <span>💬</span>
            <span>
              {post.comment_count} {post.comment_count === 1 ? 'comment' : 'comments'}
            </span>
          </div>
        </article>
      ))}
    </div>
  )
}
