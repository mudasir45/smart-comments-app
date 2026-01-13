import axios, { AxiosError } from 'axios'
import type { AxiosResponse } from 'axios'

import type {
  ApiError,
  Comment,
  CommentFormData,
  PaginatedResponse,
  Post,
  PostFormData,
} from '../types'

// Base API URL from environment variable
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Create axios instance with default configuration
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000, // 10 seconds timeout
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add auth token if available (for future authentication)
    const token = localStorage.getItem('authToken')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response: AxiosResponse) => {
    return response
  },
  (error: AxiosError) => {
    // Handle different error types
    if (error.response) {
      // Server responded with error status
      const status = error.response.status
      const data = error.response.data as { detail?: string; message?: string }

      switch (status) {
        case 401:
          // Unauthorized - clear token and redirect to login
          localStorage.removeItem('authToken')
          console.error('Unauthorized: Please log in again')
          break
        case 403:
          console.error('Forbidden: You do not have permission to access this resource')
          break
        case 404:
          console.error('Not Found: The requested resource was not found')
          break
        case 500:
          console.error('Server Error: Something went wrong on the server')
          break
        default:
          console.error(`Error ${status}: ${data?.detail || data?.message || error.message}`)
      }
    } else if (error.request) {
      // Request was made but no response received
      console.error('Network Error: Please check your internet connection')
    } else {
      // Something else happened
      console.error('Error:', error.message)
    }

    return Promise.reject(error)
  }
)

/**
 * Extract validation error messages from API error response.
 * 
 * Handles Django REST Framework validation error format:
 * { field: ["error1", "error2"], ... }
 * 
 * @param error - The axios error response
 * @returns Formatted error message string
 */
export const extractErrorMessages = (error: unknown): string => {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<ApiError>
    const errorData = axiosError.response?.data

    if (!errorData) {
      return axiosError.message || 'An error occurred'
    }

    // Check for general error message
    if (errorData.message) {
      return errorData.message
    }

    if (errorData.detail) {
      return errorData.detail
    }

    if (errorData.error) {
      return errorData.error
    }

    // Handle validation errors (field-specific errors)
    if (errorData.errors) {
      const fieldErrors: string[] = []
      Object.entries(errorData.errors).forEach(([field, messages]) => {
        if (Array.isArray(messages)) {
          messages.forEach((msg) => {
            fieldErrors.push(`${field}: ${msg}`)
          })
        } else {
          fieldErrors.push(`${field}: ${String(messages)}`)
        }
      })

      if (fieldErrors.length > 0) {
        return fieldErrors.join(', ')
      }
    }

    return 'An error occurred'
  }

  if (error instanceof Error) {
    return error.message
  }

  return 'An unknown error occurred'
}

// ============================================================================
// API Service Functions
// ============================================================================

/**
 * Fetch all posts from the API.
 * 
 * By default, this function fetches all posts by following pagination links.
 * Set `fetchAll` to `false` to only fetch the first page.
 * 
 * @param fetchAll - If true, fetch all pages. If false, only fetch first page. Default: true
 * @returns Promise that resolves to an array of posts
 * @throws Error if the API request fails
 */
export const getPosts = async (fetchAll: boolean = true): Promise<Post[]> => {
  try {
    const response = await api.get<PaginatedResponse<Post>>('/api/posts/')
    const firstPagePosts = response.data.results

    // If we only need the first page, return early
    if (!fetchAll) {
      return firstPagePosts
    }

    // Otherwise, fetch all remaining pages
    let allPosts = [...firstPagePosts]
    let nextUrl = response.data.next

    while (nextUrl) {
      // nextUrl is absolute, so we can use it directly
      const nextResponse = await api.get<PaginatedResponse<Post>>(nextUrl)
      allPosts = [...allPosts, ...nextResponse.data.results]
      nextUrl = nextResponse.data.next
    }

    return allPosts
  } catch (error) {
    const errorMessage = extractErrorMessages(error)
    throw new Error(`Failed to fetch posts: ${errorMessage}`)
  }
}

/**
 * Fetch a single post by ID, including all its comments.
 * 
 * @param id - The post ID to fetch
 * @returns Promise that resolves to a post with nested comments
 * @throws Error if the post is not found (404) or if the request fails
 */
export const getPost = async (id: number): Promise<Post> => {
  try {
    const response = await api.get<Post>(`/api/posts/${id}/`)
    return response.data
  } catch (error) {
    if (axios.isAxiosError(error) && error.response?.status === 404) {
      throw new Error(`Post with ID ${id} not found`)
    }
    const errorMessage = extractErrorMessages(error)
    throw new Error(`Failed to fetch post: ${errorMessage}`)
  }
}

/**
 * Create a new post.
 * 
 * @param data - The post form data (title and body)
 * @returns Promise that resolves to the created post
 * @throws Error if validation fails or if the request fails
 */
export const createPost = async (data: PostFormData): Promise<Post> => {
  try {
    const response = await api.post<Post>('/api/posts/', data)
    return response.data
  } catch (error) {
    const errorMessage = extractErrorMessages(error)
    throw new Error(`Failed to create post: ${errorMessage}`)
  }
}

/**
 * Create a new comment on a post.
 * 
 * The comment will be automatically classified on the backend,
 * and may be flagged for moderator review.
 * 
 * @param postId - The ID of the post to comment on
 * @param data - The comment form data (text and author)
 * @returns Promise that resolves to the created comment
 * @throws Error if validation fails or if the request fails
 */
export const createComment = async (
  postId: number,
  data: CommentFormData
): Promise<Comment> => {
  try {
    const response = await api.post<Comment>(
      `/api/posts/${postId}/comments/`,
      data
    )
    return response.data
  } catch (error) {
    // Extract validation errors or general error message
    const errorMessage = extractErrorMessages(error)
    throw new Error(`Failed to create comment: ${errorMessage}`)
  }
}

/**
 * Fetch all flagged comments for moderator review.
 * 
 * This is a bonus endpoint for moderator functionality.
 * Returns paginated results - by default fetches all flagged comments.
 * 
 * @param fetchAll - If true, fetch all pages. If false, only fetch first page. Default: true
 * @returns Promise that resolves to an array of flagged comments
 * @throws Error if the API request fails
 */
export const getFlaggedComments = async (
  fetchAll: boolean = true
): Promise<Comment[]> => {
  try {
    const response = await api.get<PaginatedResponse<Comment>>(
      '/api/comments/flagged/'
    )
    const firstPageComments = response.data.results

    // If we only need the first page, return early
    if (!fetchAll) {
      return firstPageComments
    }

    // Otherwise, fetch all remaining pages
    let allComments = [...firstPageComments]
    let nextUrl = response.data.next

    while (nextUrl) {
      // nextUrl is absolute, so we can use it directly
      const nextResponse = await api.get<PaginatedResponse<Comment>>(nextUrl)
      allComments = [...allComments, ...nextResponse.data.results]
      nextUrl = nextResponse.data.next
    }

    return allComments
  } catch (error) {
    const errorMessage = extractErrorMessages(error)
    throw new Error(`Failed to fetch flagged comments: ${errorMessage}`)
  }
}

// Export the configured axios instance
export default api
