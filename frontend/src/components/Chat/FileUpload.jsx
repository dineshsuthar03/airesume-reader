import React, { useRef, useState } from 'react'
import './FileUpload.css'

const FileUpload = ({ onFileSelect, disabled }) => {
  const fileInputRef = useRef(null)
  const [dragActive, setDragActive] = useState(false)

  const allowedTypes = [
    'application/pdf',
    'image/png',
    'image/jpeg',
    'image/jpg'
  ]

  const validateFile = (file) => {
    if (!allowedTypes.includes(file.type)) {
      alert('Invalid file type. Please upload PDF, PNG, JPG, or JPEG files only.')
      return false
    }

    const maxSize = 10 * 1024 * 1024 // 10MB
    if (file.size > maxSize) {
      alert('File size exceeds 10MB limit.')
      return false
    }

    return true
  }

  const handleFileChange = (e) => {
    const file = e.target.files[0]
    if (file && validateFile(file)) {
      onFileSelect(file)
    }
    // Reset input
    e.target.value = null
  }

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()

    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    if (disabled) return

    const file = e.dataTransfer.files[0]
    if (file && validateFile(file)) {
      onFileSelect(file)
    }
  }

  const handleClick = () => {
    if (!disabled) {
      fileInputRef.current?.click()
    }
  }

  return (
    <div className="file-upload-container">
      <input
        ref={fileInputRef}
        type="file"
        accept=".pdf,.png,.jpg,.jpeg"
        onChange={handleFileChange}
        className="file-input-hidden"
        disabled={disabled}
      />

      <div
        className={`file-upload-area ${dragActive ? 'drag-active' : ''} ${
          disabled ? 'disabled' : ''
        }`}
        onDragEnter={handleDrag}
        onDragOver={handleDrag}
        onDragLeave={handleDrag}
        onDrop={handleDrop}
        onClick={handleClick}
      >
        <div className="file-upload-icon">📄</div>
        <p className="file-upload-text">
          {disabled ? (
            'Processing...'
          ) : (
            <>
              <strong>Click to upload</strong> or drag and drop
            </>
          )}
        </p>
        <p className="file-upload-hint">
          PDF, PNG, JPG, or JPEG (max 10MB)
        </p>
      </div>
    </div>
  )
}

export default FileUpload
