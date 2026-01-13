import { useEffect, useState } from 'react'

import '../App.css'
import { getFlaggedComments, getPost } from '../services/api'
import type { Comment, Post } from '../types'

interface ModeratorViewProps {
  onViewPost: (postId: number) => void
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
 * Component for moderators to view and manage flagged comments.
 * Displays flagged comments with post context and provides links to view full posts.
 */
export default function ModeratorView({ onViewPost }: ModeratorViewProps) {
  const [flaggedComments, setFlaggedComments] = useState<Comment[]>([])
  const [postTitles, setPostTitles] = useState<Record<number, string>>({})
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  // Fetch flagged comments and their associated post titles
  useEffect(() => {
    let cancelled = false

    const fetchData = async () => {
      setIsLoading(true)
      setError(null)

      try {
        const comments = await getFlaggedComments()
        if (cancelled) return

        setFlaggedComments(comments)

        // Fetch post titles for all unique post IDs
        const uniquePostIds = [...new Set(comments.map((c) => c.post))]
        const titlesMap: Record<number, string> = {}

        // Fetch posts in parallel (limit concurrent requests)
        const fetchPromises = uniquePostIds.map(async (postId) => {
          try {
            const post = await getPost(postId)
            if (!cancelled) {
              titlesMap[postId] = post.title
            }
          } catch (err) {
            console.error(`Failed to fetch post ${postId}:`, err)
            if (!cancelled) {
              titlesMap[postId] = 'Unknown Post'
            }
          }
        })

        await Promise.all(fetchPromises)
        if (!cancelled) {
          setPostTitles(titlesMap)
        }
      } catch (err) {
        if (!cancelled) {
          const errorMessage =
            err instanceof Error ? err.message : 'Failed to load flagged comments'
          setError(errorMessage)
        }
      } finally {
        if (!cancelled) {
          setIsLoading(false)
        }
      }
    }

    fetchData()

    return () => {
      cancelled = true
    }
  }, [])

  if (isLoading) {
    return (
      <div className="loading-container">
        <div>Loading flagged comments...</div>
        <div className="loading-spinner spinner"></div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="error-container">
        <div className="error-message">{error}</div>
        <button
          onClick={() => window.location.reload()}
          className="btn btn-primary"
        >
          Retry
        </button>
      </div>
    )
  }

  if (flaggedComments.length === 0) {
    return (
      <div className="empty-state">
        <div className="empty-state-icon">✅</div>
        <h2 className="empty-state-title">No Flagged Comments</h2>
        <p className="empty-state-message">
          All comments are clean! There are no comments requiring review at this time.
        </p>
      </div>
    )
  }

  return (
    <div>
      <div className="moderator-alert">
        <h2 className="moderator-alert-title">⚠️ Moderator Review Required</h2>
        <p className="moderator-alert-message">
          {flaggedComments.length}{' '}
          {flaggedComments.length === 1 ? 'comment' : 'comments'} flagged for review
        </p>
      </div>

      <div>
        {flaggedComments.map((comment) => (
          <div key={comment.id} className="flagged-comment-card">
            {/* Comment Header */}
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                marginBottom: '1rem',
                flexWrap: 'wrap',
                gap: '0.5rem',
              }}
            >
              <div>
                <div className="comment-flagged-badge" style={{ position: 'relative', top: 0, right: 0, marginBottom: '0.5rem' }}>
                  <span>🚩</span>
                  <span>FLAGGED</span>
                </div>
                <div style={{ fontSize: '0.875rem', color: '#999' }}>
                  {formatDate(comment.created_at)}
                </div>
              </div>
            </div>

            {/* Post Title */}
            <div style={{ marginBottom: '1rem' }}>
              <div style={{ fontSize: '0.875rem', color: '#666', marginBottom: '0.25rem' }}>
                Post:
              </div>
              <button
                onClick={() => onViewPost(comment.post)}
                className="btn btn-primary"
                style={{ fontSize: '0.875rem' }}
              >
                📄 {postTitles[comment.post] || 'Loading...'} →
              </button>
            </div>

            {/* Author */}
            <div style={{ marginBottom: '0.75rem' }}>
              <strong style={{ color: '#c33', fontSize: '1rem' }}>
                {comment.author}
              </strong>
            </div>

            {/* Comment Text */}
            <div
              style={{
                padding: '1rem',
                backgroundColor: '#f8f9fa',
                borderRadius: '4px',
                color: '#333',
                lineHeight: '1.6',
                whiteSpace: 'pre-wrap',
                wordBreak: 'break-word',
              }}
            >
              {comment.text}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
