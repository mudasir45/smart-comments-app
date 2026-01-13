/**
 * TypeScript type definitions for the Smart Comments application
 * 
 * These interfaces match the backend Django REST Framework serializers
 * to ensure type safety across the frontend and backend.
 */

// ============================================================================
// Core Data Models
// ============================================================================

/**
 * Represents a blog post in the system.
 * When fetching a single post, comments are included in the response.
 */
export interface Post {
  id: number
  title: string
  body: string
  created_at: string
  comment_count: number
  comments?: Comment[]
}

export interface Comment {
  id: number
  text: string
  author: string
  post: number
  created_at: string
  flagged: boolean
}

// ============================================================================
// API Response Types
// ============================================================================

export interface ApiError {
  message?: string
  detail?: string
  errors?: Record<string, string[]>
  error?: string
}

export interface PaginatedResponse<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

// ============================================================================
// Form Data Types
// ============================================================================
export interface CommentFormData {
  text: string
  author: string
}

export interface PostFormData {
  title: string
  body: string
}
