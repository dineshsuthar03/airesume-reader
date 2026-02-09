import React from 'react'
import ResumeTable from './ResumeTable'
import './MessageBubble.css'

const MessageBubble = ({ message }) => {
  const { type, text, data, isProcessing, isError, timestamp } = message

  const formatTime = (date) => {
    return new Date(date).toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  return (
    <div className={`message-wrapper ${type}`}>
      <div className={`message-bubble ${type} ${isError ? 'error' : ''}`}>
        {/* Avatar */}
        <div className="message-avatar">
          {type === 'bot' ? '🤖' : '👤'}
        </div>

        {/* Content */}
        <div className="message-content-wrapper">
          <div className="message-content">
            <p className="message-text">{text}</p>

            {/* Processing Indicator */}
            {isProcessing && (
              <div className="processing-indicator">
                <span className="dot"></span>
                <span className="dot"></span>
                <span className="dot"></span>
              </div>
            )}

            {/* Resume Data Table */}
            {data && <ResumeTable data={data} />}
          </div>

          {/* Timestamp */}
          <div className="message-timestamp">{formatTime(timestamp)}</div>
        </div>
      </div>
    </div>
  )
}

export default MessageBubble
