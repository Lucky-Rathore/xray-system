import { useState, useEffect } from 'react'
import TraceList from './components/TraceList'
import TraceViewer from './components/TraceViewer'
import './App.css'

const API_BASE = 'http://localhost:8000'

function App() {
  const [traces, setTraces] = useState([])
  const [selectedTrace, setSelectedTrace] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchTraces()
  }, [])

  const fetchTraces = async () => {
    try {
      setLoading(true)
      setError(null)
      const response = await fetch(`${API_BASE}/api/traces`)
      if (!response.ok) throw new Error('Failed to fetch traces')
      const data = await response.json()
      setTraces(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const fetchTraceDetail = async (traceId) => {
    try {
      setLoading(true)
      setError(null)
      const response = await fetch(`${API_BASE}/api/traces/${traceId}`)
      if (!response.ok) throw new Error('Failed to fetch trace details')
      const data = await response.json()
      setSelectedTrace(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const runDemo = async () => {
    try {
      setLoading(true)
      setError(null)
      const response = await fetch(`${API_BASE}/api/demo/run`, { method: 'POST' })
      if (!response.ok) throw new Error('Failed to run demo')
      const data = await response.json()

      // Refresh traces and auto-select the new one
      await fetchTraces()
      await fetchTraceDetail(data.trace_id)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <header className="header">
        <div className="header-content">
          <h1>X-Ray Dashboard</h1>
          <p>Multi-Step Decision Debugging</p>
        </div>
        <button
          className="run-demo-btn"
          onClick={runDemo}
          disabled={loading}
        >
          {loading ? 'Running...' : 'Run Demo Pipeline'}
        </button>
      </header>

      {error && (
        <div className="error-banner">
          Error: {error}
        </div>
      )}

      <div className="main-content">
        <aside className="sidebar">
          <TraceList
            traces={traces}
            selectedTraceId={selectedTrace?.trace_id}
            onSelectTrace={fetchTraceDetail}
            loading={loading}
          />
        </aside>

        <main className="content">
          {loading && !selectedTrace ? (
            <div className="loading">Loading...</div>
          ) : selectedTrace ? (
            <TraceViewer trace={selectedTrace} />
          ) : (
            <div className="empty-state">
              <h2>No trace selected</h2>
              <p>Select a trace from the sidebar or run the demo pipeline to get started</p>
            </div>
          )}
        </main>
      </div>
    </div>
  )
}

export default App
