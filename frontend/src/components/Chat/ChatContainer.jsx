import React, { useState, useRef, useEffect } from 'react'
import MessageBubble from './MessageBubble'
import FileUpload from './FileUpload'
import { uploadResume } from '../../services/api'
import './ChatContainer.css'

const ChatContainer = () => {
  const [messages, setMessages] = useState([
    {
      id: 1,
      type: 'bot',
      text: "Hello! 👋 I'm your AI Resume Reader. Upload your resume (PDF or image) and I'll extract key information for you.",
      timestamp: new Date()
    }
  ])
  const [isProcessing, setIsProcessing] = useState(false)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const addMessage = (message) => {
    setMessages((prev) => [...prev, { ...message, id: Date.now() + Math.random() }])
  }

  const removeProcessingMessage = () => {
    setMessages((prev) => prev.filter((m) => !m.isProcessing))
  }

  const handleFileUpload = async (file) => {
    // Add user message
    addMessage({
      type: 'user',
      text: `📎 Uploaded: ${file.name}`,
      timestamp: new Date()
    })

    // Add processing message
    addMessage({
      type: 'bot',
      text: '🔄 Processing your resume... This may take a moment while I analyze the document.',
      isProcessing: true,
      timestamp: new Date()
    })

    setIsProcessing(true)

    try {
      const response = await uploadResume(file)

      // Remove processing message
      removeProcessingMessage()

      // Add success message with data
      addMessage({
        type: 'bot',
        text: '✅ Great! I\'ve successfully extracted the following information from your resume:',
        data: response.data.data,
        timestamp: new Date()
      })
    } catch (error) {
      // Remove processing message
      removeProcessingMessage()

      // Get error message
      const errorMessage =
        error.response?.data?.detail ||
        error.response?.data?.message ||
        error.message ||
        'An unexpected error occurred while processing your resume.'

      // Add error message
      addMessage({
        type: 'bot',
        text: `❌ Sorry, I encountered an error: ${errorMessage}`,
        isError: true,
        timestamp: new Date()
      })
    } finally {
      setIsProcessing(false)
    }
  }

  return (
    <div className="chat-container">
      <div className="chat-header">
        <div className="chat-title">
          <h1>🤖 AI Resume Reader</h1>
          <p>Upload a resume to extract information using AI</p>
        </div>
      </div>

      <div className="messages-area">
        <div className="messages-inner">
          {messages.map((message) => (
            <MessageBubble key={message.id} message={message} />
          ))}
          <div ref={messagesEndRef} />
        </div>
      </div>

      <div className="input-area">
        <FileUpload onFileSelect={handleFileUpload} disabled={isProcessing} />
      </div>
    </div>
  )
}

export default ChatContainer
