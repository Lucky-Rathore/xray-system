import './TraceList.css'

function TraceList({ traces, selectedTraceId, onSelectTrace, loading }) {
  const formatDate = (isoString) => {
    const date = new Date(isoString)
    return date.toLocaleString()
  }

  const getStatusBadge = (status) => {
    const statusMap = {
      completed: { label: 'Completed', className: 'status-completed' },
      running: { label: 'Running', className: 'status-running' },
      failed: { label: 'Failed', className: 'status-failed' }
    }
    const config = statusMap[status] || statusMap.completed
    return <span className={`status-badge ${config.className}`}>{config.label}</span>
  }

  return (
    <div className="trace-list">
      <div className="trace-list-header">
        <h2>Execution Traces</h2>
        <span className="trace-count">{traces.length} traces</span>
      </div>

      {loading && traces.length === 0 ? (
        <div className="trace-list-loading">Loading traces...</div>
      ) : traces.length === 0 ? (
        <div className="trace-list-empty">
          No traces yet. Run the demo to create one.
        </div>
      ) : (
        <ul className="trace-items">
          {traces.map((trace) => (
            <li
              key={trace.trace_id}
              className={`trace-item ${selectedTraceId === trace.trace_id ? 'selected' : ''}`}
              onClick={() => onSelectTrace(trace.trace_id)}
            >
              <div className="trace-item-header">
                <h3>{trace.name}</h3>
                {getStatusBadge(trace.status)}
              </div>
              <div className="trace-item-meta">
                <span className="trace-steps">{trace.steps_count} steps</span>
                <span className="trace-time">{formatDate(trace.timestamp)}</span>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

export default TraceList
