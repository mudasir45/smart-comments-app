import { useEffect, useState } from 'react'
import api, { getErrorMessage } from './services/api'
import './App.css'

interface HelloResponse {
  message: string
  backend: string
  status: string
}

function App() {
  const [data, setData] = useState<HelloResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchHello = async () => {
      try {
        setLoading(true)
        setError(null)
        const response = await api.get<HelloResponse>('/api/comments/hello/')
        setData(response.data)
      } catch (err) {
        setError(getErrorMessage(err))
      } finally {
        setLoading(false)
      }
    }

    fetchHello()
  }, [])

  return (
    <div style={{ padding: '2rem', maxWidth: '800px', margin: '0 auto' }}>
      <h1>Smart Comments App - Connection Test</h1>
      
      <div style={{ 
        marginTop: '2rem', 
        padding: '1.5rem', 
        border: '1px solid #ddd', 
        borderRadius: '8px',
        backgroundColor: '#f9f9f9'
      }}>
        <h2>Backend Connection Status</h2>
        
        {loading && <p>Loading...</p>}
        
        {error && (
          <div style={{ color: 'red', padding: '1rem', backgroundColor: '#ffe6e6', borderRadius: '4px' }}>
            <strong>Error:</strong> {error}
            <p style={{ marginTop: '0.5rem', fontSize: '0.9rem' }}>
              Make sure the backend is running on port 8000
            </p>
          </div>
        )}
        
        {data && (
          <div style={{ color: 'green', padding: '1rem', backgroundColor: '#e6ffe6', borderRadius: '4px' }}>
            <p><strong>✅ Connection Successful!</strong></p>
            <p><strong>Message:</strong> {data.message}</p>
            <p><strong>Backend:</strong> {data.backend}</p>
            <p><strong>Status:</strong> {data.status}</p>
          </div>
        )}
      </div>

      <div style={{ marginTop: '2rem', fontSize: '0.9rem', color: '#666' }}>
        <p>If you see the green success message above, your Docker setup is working correctly!</p>
        <p>Frontend (React) ↔️ Backend (Django) connection is established.</p>
      </div>
    </div>
  )
}

export default App
