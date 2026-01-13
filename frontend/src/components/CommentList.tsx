import '../App.css'
import type { Comment } from '../types'

interface CommentListProps {
  comments: Comment[]
}

/**
 * Formats a date string to a readable format.
 */
const formatDate = (dateString: string): string => {
  try {
    const date = new Date(dateString)
    return date.toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  } catch {
    return dateString
  }
}

/**
 * Component that displays a list of comments.
 * Highlights flagged comments with different styling.
 */
export default function CommentList({ comments }: CommentListProps) {
  if (comments.length === 0) {
    return (
      <div className="comment-empty">
        No comments yet. Be the first to comment!
      </div>
    )
  }

  return (
    <div className="comment-section">
      <h3 className="comment-list-title">
        Comments ({comments.length})
      </h3>
      <div>
        {comments.map((comment) => (
          <div
            key={comment.id}
            className={`comment-card ${
              comment.flagged ? 'comment-card-flagged' : 'comment-card-normal'
            }`}
          >
            {/* Flagged Badge */}
            {comment.flagged && (
              <div className="comment-flagged-badge">
                <span>⚠️</span>
                <span>Flagged for Review</span>
              </div>
            )}

            {/* Comment Header */}
            <div className="comment-header">
              <strong
                className={
                  comment.flagged ? 'comment-author-flagged' : 'comment-author'
                }
              >
                {comment.author}
              </strong>
              <span className="comment-date">{formatDate(comment.created_at)}</span>
            </div>

            {/* Comment Text */}
            <div className="comment-text">{comment.text}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
