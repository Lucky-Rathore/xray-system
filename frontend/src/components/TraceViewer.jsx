import { useState } from 'react'
import './TraceViewer.css'

function TraceViewer({ trace }) {
  const [expandedSteps, setExpandedSteps] = useState(new Set([0]))

  const toggleStep = (index) => {
    const newExpanded = new Set(expandedSteps)
    if (newExpanded.has(index)) {
      newExpanded.delete(index)
    } else {
      newExpanded.add(index)
    }
    setExpandedSteps(newExpanded)
  }

  const formatDate = (isoString) => {
    const date = new Date(isoString)
    return date.toLocaleString()
  }

  const renderValue = (value, depth = 0) => {
    if (value === null) return <span className="value-null">null</span>
    if (value === undefined) return <span className="value-undefined">undefined</span>
    if (typeof value === 'boolean') return <span className="value-boolean">{String(value)}</span>
    if (typeof value === 'number') return <span className="value-number">{value}</span>
    if (typeof value === 'string') return <span className="value-string">"{value}"</span>

    if (Array.isArray(value)) {
      if (value.length === 0) return <span className="value-array">[]</span>
      if (depth > 2) return <span className="value-array">[{value.length} items]</span>

      return (
        <div className="value-array-expanded">
          {value.map((item, i) => (
            <div key={i} className="array-item">
              <span className="array-index">[{i}]</span>
              {renderValue(item, depth + 1)}
            </div>
          ))}
        </div>
      )
    }

    if (typeof value === 'object') {
      const keys = Object.keys(value)
      if (keys.length === 0) return <span className="value-object">{'{}'}</span>
      if (depth > 2) return <span className="value-object">{`{${keys.length} keys}`}</span>

      return (
        <div className="value-object-expanded">
          {keys.map((key) => (
            <div key={key} className="object-property">
              <span className="object-key">{key}:</span>
              {renderValue(value[key], depth + 1)}
            </div>
          ))}
        </div>
      )
    }

    return String(value)
  }

  const renderSection = (title, data, className = '') => {
    if (!data || (typeof data === 'object' && Object.keys(data).length === 0)) {
      return null
    }

    return (
      <div className={`step-section ${className}`}>
        <h4>{title}</h4>
        <div className="section-content">
          {renderValue(data)}
        </div>
      </div>
    )
  }

  return (
    <div className="trace-viewer">
      <div className="trace-header">
        <div>
          <h2>{trace.name}</h2>
          <p className="trace-id">Trace ID: {trace.trace_id}</p>
        </div>
        <div className="trace-meta">
          <span className={`trace-status status-${trace.status}`}>
            {trace.status}
          </span>
          <span className="trace-time">{formatDate(trace.timestamp)}</span>
        </div>
      </div>

      {trace.error && (
        <div className="trace-error">
          <strong>Error:</strong> {trace.error}
        </div>
      )}

      <div className="steps-timeline">
        {trace.steps.map((step, index) => (
          <div key={index} className="step-card">
            <div
              className="step-header"
              onClick={() => toggleStep(index)}
            >
              <div className="step-title-section">
                <div className="step-number">{index + 1}</div>
                <div>
                  <h3>{step.step_name}</h3>
                  {step.duration_ms && (
                    <span className="step-duration">
                      {step.duration_ms.toFixed(2)}ms
                    </span>
                  )}
                </div>
              </div>
              <button className="expand-btn">
                {expandedSteps.has(index) ? '−' : '+'}
              </button>
            </div>

            {expandedSteps.has(index) && (
              <div className="step-body">
                {step.reasoning && (
                  <div className="step-reasoning">
                    <div className="reasoning-icon">💡</div>
                    <div>
                      <strong>Reasoning:</strong>
                      <p>{step.reasoning}</p>
                    </div>
                  </div>
                )}

                {renderSection('Input', step.input_data, 'input-section')}
                {renderSection('Output', step.output_data, 'output-section')}
                {renderSection('Metadata', step.metadata, 'metadata-section')}
              </div>
            )}
          </div>
        ))}
      </div>

      {trace.steps.length === 0 && (
        <div className="no-steps">
          No steps recorded in this trace.
        </div>
      )}
    </div>
  )
}

export default TraceViewer
