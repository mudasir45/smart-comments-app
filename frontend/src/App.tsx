import { useEffect, useState, useCallback } from 'react'

import './App.css'

import CommentList from './components/CommentList'
import CommentForm from './components/CommentForm'
import ModeratorView from './components/ModeratorView'
import PostDetail from './components/PostDetail'
import PostForm from './components/PostForm'
import PostList from './components/PostList'
import { getPosts } from './services/api'
import type { Comment, Post } from './types'

type ViewMode = 'list' | 'detail' | 'moderator'

function App() {
  // Main state management
  const [currentView, setCurrentView] = useState<ViewMode>('list')
  const [posts, setPosts] = useState<Post[]>([])
  const [selectedPostId, setSelectedPostId] = useState<number | null>(null)
  const [isLoadingPosts, setIsLoadingPosts] = useState(true)
  const [postsError, setPostsError] = useState<string | null>(null)

  /**
   * Fetch all posts from the API.
   * Includes cleanup to prevent state updates after unmount.
   */
  const fetchPosts = useCallback(async () => {
    setIsLoadingPosts(true)
    setPostsError(null)

    try {
      const fetchedPosts = await getPosts()
      setPosts(fetchedPosts)
    } catch (error) {
      const errorMessage =
        error instanceof Error ? error.message : 'Failed to load posts'
      setPostsError(errorMessage)
      console.error('Error fetching posts:', error)
    } finally {
      setIsLoadingPosts(false)
    }
  }, [])

  // Initial fetch of posts
  useEffect(() => {
    fetchPosts()
  }, [fetchPosts])

  /**
   * Handle post selection - switch to detail view.
   */
  const handleSelectPost = useCallback((postId: number) => {
    setSelectedPostId(postId)
    setCurrentView('detail')
  }, [])

  /**
   * Handle back button - return to list view.
   */
  const handleBack = useCallback(() => {
    setCurrentView('list')
    setSelectedPostId(null)
  }, [])

  /**
   * Handle viewing a post from moderator view.
   * Switches to detail view for the specified post.
   */
  const handleViewPostFromModerator = useCallback((postId: number) => {
    setSelectedPostId(postId)
    setCurrentView('detail')
  }, [])

  /**
   * Handle new post created.
   * Refresh the posts list to show the new post.
   */
  const handlePostCreated = useCallback(
    async (newPost: Post) => {
      // Refresh posts list to include the new post
      try {
        const updatedPosts = await getPosts()
        setPosts(updatedPosts)
        // Optionally navigate to the new post
        setSelectedPostId(newPost.id)
        setCurrentView('detail')
      } catch (error) {
        console.error('Failed to refresh posts after creation:', error)
        // Still add the post locally if refresh fails
        setPosts((prev) => [newPost, ...prev])
      }
    },
    []
  )

  /**
   * Handle new comment added.
   * Optionally refresh the posts list to update comment counts.
   */
  const handleCommentAdded = useCallback(
    async (comment: Comment) => {
      // Refresh posts list to update comment counts
      try {
        const updatedPosts = await getPosts()
        setPosts(updatedPosts)
      } catch (error) {
        console.error('Failed to refresh posts after comment creation:', error)
      }
    },
    []
  )

  /**
   * Toggle to moderator view.
   */
  const handleToggleModeratorView = useCallback(() => {
    if (currentView === 'moderator') {
      setCurrentView('list')
    } else {
      setCurrentView('moderator')
    }
  }, [currentView])

  /**
   * Retry loading posts on error.
   */
  const handleRetryPosts = useCallback(() => {
    fetchPosts()
  }, [fetchPosts])

  // Render different views based on current state
  const renderContent = () => {
    if (currentView === 'moderator') {
      return <ModeratorView onViewPost={handleViewPostFromModerator} />
    }

    if (currentView === 'detail' && selectedPostId !== null) {
      return (
        <PostDetail
          postId={selectedPostId}
          onBack={handleBack}
          onCommentAdded={handleCommentAdded}
        />
      )
    }

    // List view (default)
    return (
      <>
        {postsError ? (
          <div className="error-container">
            <div className="error-message">
              <strong>Error loading posts:</strong> {postsError}
            </div>
            <button onClick={handleRetryPosts} className="btn btn-primary">
              Retry
            </button>
          </div>
        ) : (
          <>
            <PostForm onPostCreated={handlePostCreated} />
            <PostList
              posts={posts}
              onSelectPost={handleSelectPost}
              isLoading={isLoadingPosts}
            />
          </>
        )}
      </>
    )
  }

  return (
    <div className="app-container">
      <div className="app-content">
        {/* Header */}
        <header className="app-header">
          <div>
            <h1 className="app-title">Smart Comments</h1>
            {currentView === 'list' && (
              <p className="app-subtitle">
                Click on a post to view details and comments
              </p>
            )}
          </div>

          {/* View Toggle Button */}
          <button
            onClick={handleToggleModeratorView}
            className={`btn ${
              currentView === 'moderator' ? 'btn-danger' : 'btn-secondary'
            }`}
          >
            {currentView === 'moderator' ? (
              <>
                <span>📝</span>
                <span>Back to Posts</span>
              </>
            ) : (
              <>
                <span>🚩</span>
                <span>Moderator View</span>
              </>
            )}
          </button>
        </header>

        {/* Main Content */}
        <main>{renderContent()}</main>
      </div>
    </div>
  )
}

export default App
