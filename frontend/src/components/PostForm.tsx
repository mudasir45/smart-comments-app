import { useState, FormEvent } from 'react'

import { createPost } from '../services/api'
import type { Post, PostFormData } from '../types'
import '../App.css'

interface PostFormProps {
  onPostCreated: (post: Post) => void
}

/**
 * Form component for creating a new post.
 */
export default function PostForm({ onPostCreated }: PostFormProps) {
  const [formData, setFormData] = useState<PostFormData>({
    title: '',
    body: '',
  })
  const [errors, setErrors] = useState<Partial<Record<keyof PostFormData, string>>>({})
  const [apiError, setApiError] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [isExpanded, setIsExpanded] = useState(false)

  // Validation rules matching backend serializer
  const MAX_TITLE_LENGTH = 200
  const MIN_TITLE_LENGTH = 1

  /**
   * Validate form fields on the client side.
   */
  const validateForm = (): boolean => {
    const newErrors: Partial<Record<keyof PostFormData, string>> = {}

    // Validate title
    const titleTrimmed = formData.title.trim()
    if (!titleTrimmed) {
      newErrors.title = 'Title cannot be empty.'
    } else if (titleTrimmed.length < MIN_TITLE_LENGTH) {
      newErrors.title = `Title must be at least ${MIN_TITLE_LENGTH} character long.`
    } else if (formData.title.length > MAX_TITLE_LENGTH) {
      newErrors.title = `Title cannot exceed ${MAX_TITLE_LENGTH} characters.`
    }

    // Validate body
    const bodyTrimmed = formData.body.trim()
    if (!bodyTrimmed) {
      newErrors.body = 'Post body cannot be empty.'
    }

    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  /**
   * Handle input field changes.
   */
  const handleChange = (field: keyof PostFormData) => (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
  ) => {
    const value = e.target.value

    setFormData((prev) => ({
      ...prev,
      [field]: value,
    }))

    // Clear error for this field when user starts typing
    if (errors[field]) {
      setErrors((prev) => {
        const newErrors = { ...prev }
        delete newErrors[field]
        return newErrors
      })
    }

    // Clear API error when user makes changes
    if (apiError) {
      setApiError(null)
    }
  }

  /**
   * Handle form submission.
   */
  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()

    setApiError(null)

    if (!validateForm()) {
      return
    }

    setIsSubmitting(true)

    try {
      const data: PostFormData = {
        title: formData.title.trim(),
        body: formData.body.trim(),
      }

      const newPost = await createPost(data)

      // Clear form on success
      setFormData({
        title: '',
        body: '',
      })
      setErrors({})
      setIsExpanded(false)

      // Notify parent component
      onPostCreated(newPost)
    } catch (error) {
      const errorMessage =
        error instanceof Error ? error.message : 'Failed to create post. Please try again.'
      setApiError(errorMessage)
    } finally {
      setIsSubmitting(false)
    }
  }

  const remainingTitleChars = MAX_TITLE_LENGTH - formData.title.length

  if (!isExpanded) {
    return (
      <div className="card" style={{ marginBottom: '2rem' }}>
        <button
          onClick={() => setIsExpanded(true)}
          className="btn btn-primary"
          style={{ width: '100%' }}
        >
          ➕ Create New Post
        </button>
      </div>
    )
  }

  return (
    <div className="form-container" style={{ marginBottom: '2rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h3 className="form-title">Create New Post</h3>
        <button
          onClick={() => {
            setIsExpanded(false)
            setFormData({ title: '', body: '' })
            setErrors({})
            setApiError(null)
          }}
          className="btn btn-secondary"
          style={{ padding: '0.5rem 1rem', fontSize: '0.875rem' }}
          disabled={isSubmitting}
        >
          ✕ Cancel
        </button>
      </div>

      <form onSubmit={handleSubmit}>
        {apiError && <div className="form-error-message">{apiError}</div>}

        <div className="form-group">
          <label htmlFor="post-title" className="form-label">
            Title <span className="required">*</span>
          </label>
          <input
            id="post-title"
            type="text"
            value={formData.title}
            onChange={handleChange('title')}
            disabled={isSubmitting}
            maxLength={MAX_TITLE_LENGTH}
            className={`form-input ${errors.title ? 'form-input-error' : ''}`}
            placeholder="Enter post title"
          />
          <div className="form-helper">
            {errors.title && <span className="form-error">{errors.title}</span>}
            {!errors.title && <span></span>}
            <span className={remainingTitleChars < 20 ? 'form-helper-warning' : ''}>
              {remainingTitleChars} characters remaining
            </span>
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="post-body" className="form-label">
            Content <span className="required">*</span>
          </label>
          <textarea
            id="post-body"
            value={formData.body}
            onChange={handleChange('body')}
            disabled={isSubmitting}
            rows={8}
            className={`form-textarea ${errors.body ? 'form-textarea-error' : ''}`}
            placeholder="Write your post content here..."
          />
          {errors.body && <div className="form-error">{errors.body}</div>}
        </div>

        <div style={{ display: 'flex', gap: '1rem' }}>
          <button type="submit" disabled={isSubmitting} className="btn btn-success">
            {isSubmitting ? 'Creating...' : 'Create Post'}
          </button>
          <button
            type="button"
            onClick={() => {
              setFormData({ title: '', body: '' })
              setErrors({})
              setApiError(null)
            }}
            disabled={isSubmitting}
            className="btn btn-secondary"
          >
            Clear
          </button>
        </div>
      </form>
    </div>
  )
}
