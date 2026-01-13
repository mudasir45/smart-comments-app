import axios from 'axios'
import type { AxiosError, AxiosResponse } from 'axios'

// Base API URL from environment variable
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Create axios instance with default configuration
// Type is inferred from axios.create() return type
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
          // You can add redirect logic here if needed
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

// TypeScript types for API responses
export interface ApiResponse<T = unknown> {
  data: T
  message?: string
  status?: number
}

export interface ApiError {
  detail?: string
  message?: string
  status?: number
  errors?: Record<string, string[]>
}

// Helper function to extract error message
export const getErrorMessage = (error: unknown): string => {
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<ApiError>
    if (axiosError.response?.data) {
      return (
        axiosError.response.data.detail ||
        axiosError.response.data.message ||
        'An error occurred'
      )
    }
    return error.message || 'Network error occurred'
  }
  if (error instanceof Error) {
    return error.message
  }
  return 'An unknown error occurred'
}

// Export the configured axios instance
export default api
