import { useEffect, useState } from 'react'

import '../App.css'
import { getPost } from '../services/api'
import type { Comment, Post } from '../types'
import CommentForm from './CommentForm'
import CommentList from './CommentList'

interface PostDetailProps {
  postId: number
  onBack: () => void
  onCommentAdded?: (comment: Comment) => void
}

/**
 * Formats a date string to a readable format.
 */
const formatDate = (dateString: string): string => {
  try {
    const date = new Date(dateString)
    return date.toLocaleString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  } catch {
    return dateString
  }
}

/**
 * Component that displays a single post with all its comments.
 * Includes a form to add new comments and a back button.
 */
export default function PostDetail({ postId, onBack, onCommentAdded }: PostDetailProps) {
  const [post, setPost] = useState<Post | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  // Fetch post data
  useEffect(() => {
    let cancelled = false

    const fetchPost = async () => {
      setIsLoading(true)
      setError(null)

      try {
        const postData = await getPost(postId)
        if (!cancelled) {
          setPost(postData)
        }
      } catch (err) {
        if (!cancelled) {
          const errorMessage = err instanceof Error ? err.message : 'Failed to load post'
          setError(errorMessage)
        }
      } finally {
        if (!cancelled) {
          setIsLoading(false)
        }
      }
    }

    fetchPost()

    return () => {
      cancelled = true
    }
  }, [postId])

  // Handle new comment added - refresh post to show the new comment
  const handleCommentAdded = async (newComment: Comment) => {
    // Notify parent component if callback provided
    if (onCommentAdded) {
      onCommentAdded(newComment)
    }

    // Refresh post data to show the new comment in the list
    try {
      const updatedPost = await getPost(postId)
      setPost(updatedPost)
    } catch (err) {
      // Silently fail - the comment was created, we just couldn't refresh
      console.error('Failed to refresh post after comment creation:', err)
    }
  }

  if (isLoading) {
    return (
      <div className="loading-container">
        <div>Loading post...</div>
        <div className="loading-spinner spinner"></div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="error-container">
        <div className="error-message">{error}</div>
        <button onClick={onBack} className="btn btn-secondary">
          ← Back to Posts
        </button>
      </div>
    )
  }

  if (!post) {
    return (
      <div className="empty-state">
        <p className="empty-state-title">Post not found.</p>
      </div>
    )
  }

  const comments = post.comments || []

  return (
    <div>
      {/* Back Button */}
      <button onClick={onBack} className="btn btn-secondary" style={{ marginBottom: '1.5rem' }}>
        ← Back to Posts
      </button>

      {/* Post Content */}
      <article className="card post-detail-card">
        <h1 className="post-detail-title">{post.title}</h1>
        <div className="post-detail-date">Posted on {formatDate(post.created_at)}</div>
        <div className="post-detail-body">{post.body}</div>
      </article>

      {/* Comments List */}
      <CommentList comments={comments} />

      {/* Comment Form */}
      <CommentForm postId={postId} onCommentAdded={handleCommentAdded} />
    </div>
  )
}
