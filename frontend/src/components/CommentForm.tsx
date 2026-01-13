import { useState, FormEvent } from 'react'

import '../App.css'
import { createComment } from '../services/api'
import type { Comment, CommentFormData } from '../types'

interface CommentFormProps {
  postId: number
  onCommentAdded: (comment: Comment) => void
}

/**
 * Form component for creating a new comment on a post.
 * 
 * Handles client-side validation, API submission, and displays errors.
 * Clears the form after successful submission.
 */
export default function CommentForm({ postId, onCommentAdded }: CommentFormProps) {
  const [formData, setFormData] = useState<CommentFormData>({
    author: '',
    text: '',
  })
  const [errors, setErrors] = useState<Partial<Record<keyof CommentFormData, string>>>({})
  const [apiError, setApiError] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)

  // Validation rules matching backend serializer
  const MAX_AUTHOR_LENGTH = 100
  const MAX_TEXT_LENGTH = 1000

  /**
   * Validate form fields on the client side.
   * Returns true if valid, false otherwise.
   */
  const validateForm = (): boolean => {
    const newErrors: Partial<Record<keyof CommentFormData, string>> = {}

    // Validate author
    const authorTrimmed = formData.author.trim()
    if (!authorTrimmed) {
      newErrors.author = 'Author name is required and cannot be empty.'
    } else if (formData.author.length > MAX_AUTHOR_LENGTH) {
      newErrors.author = `Author name cannot exceed ${MAX_AUTHOR_LENGTH} characters.`
    }

    // Validate text
    const textTrimmed = formData.text.trim()
    if (!textTrimmed) {
      newErrors.text = 'Comment text is required and cannot be empty.'
    } else if (formData.text.length > MAX_TEXT_LENGTH) {
      newErrors.text = `Comment text cannot exceed ${MAX_TEXT_LENGTH} characters.`
    }

    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  /**
   * Handle input field changes.
   */
  const handleChange = (field: keyof CommentFormData) => (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
  ) => {
    const value = e.target.value

    // Update form data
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

    // Clear previous API errors
    setApiError(null)

    // Validate form
    if (!validateForm()) {
      return
    }

    setIsSubmitting(true)

    try {
      // Prepare data with trimmed values
      const data: CommentFormData = {
        author: formData.author.trim(),
        text: formData.text.trim(),
      }

      // Submit to API
      const newComment = await createComment(postId, data)

      // Clear form on success
      setFormData({
        author: '',
        text: '',
      })
      setErrors({})

      // Notify parent component
      onCommentAdded(newComment)
    } catch (error) {
      // Extract error message from API response
      const errorMessage =
        error instanceof Error ? error.message : 'Failed to create comment. Please try again.'
      setApiError(errorMessage)
    } finally {
      setIsSubmitting(false)
    }
  }

  const remainingTextChars = MAX_TEXT_LENGTH - formData.text.length
  const remainingAuthorChars = MAX_AUTHOR_LENGTH - formData.author.length

  return (
    <div className="form-container">
      <h3 className="form-title">Add a Comment</h3>

      <form onSubmit={handleSubmit}>
        {/* API Error Display */}
        {apiError && <div className="form-error-message">{apiError}</div>}

        {/* Author Field */}
        <div className="form-group">
          <label htmlFor="comment-author" className="form-label">
            Your Name <span className="required">*</span>
          </label>
          <input
            id="comment-author"
            type="text"
            value={formData.author}
            onChange={handleChange('author')}
            disabled={isSubmitting}
            maxLength={MAX_AUTHOR_LENGTH}
            className={`form-input ${errors.author ? 'form-input-error' : ''}`}
            placeholder="Enter your name"
          />
          <div className="form-helper">
            {errors.author && <span className="form-error">{errors.author}</span>}
            {!errors.author && <span></span>}
            <span className={remainingAuthorChars < 20 ? 'form-helper-warning' : ''}>
              {remainingAuthorChars} characters remaining
            </span>
          </div>
        </div>

        {/* Comment Text Field */}
        <div className="form-group">
          <label htmlFor="comment-text" className="form-label">
            Comment <span className="required">*</span>
          </label>
          <textarea
            id="comment-text"
            value={formData.text}
            onChange={handleChange('text')}
            disabled={isSubmitting}
            maxLength={MAX_TEXT_LENGTH}
            rows={6}
            className={`form-textarea ${errors.text ? 'form-textarea-error' : ''}`}
            placeholder="Enter your comment..."
          />
          <div className="form-helper">
            {errors.text && <span className="form-error">{errors.text}</span>}
            {!errors.text && <span></span>}
            <span className={remainingTextChars < 50 ? 'form-helper-warning' : ''}>
              {remainingTextChars} characters remaining
            </span>
          </div>
        </div>

        {/* Submit Button */}
        <button type="submit" disabled={isSubmitting} className="btn btn-primary">
          {isSubmitting ? 'Submitting...' : 'Submit Comment'}
        </button>
      </form>
    </div>
  )
}
