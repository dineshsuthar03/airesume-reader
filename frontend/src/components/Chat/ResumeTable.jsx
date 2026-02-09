import React from 'react'
import './ResumeTable.css'

const ResumeTable = ({ data }) => {
  const formatValue = (value) => {
    if (value === null || value === undefined) {
      return <span className="not-found">Not found</span>
    }

    if (Array.isArray(value)) {
      if (value.length === 0) {
        return <span className="not-found">Not found</span>
      }
      return (
        <ul className="resume-list">
          {value.map((item, index) => (
            <li key={index}>{item}</li>
          ))}
        </ul>
      )
    }

    return value
  }

  const fields = [
    { label: 'Name', key: 'name', icon: '👤' },
    { label: 'Email', key: 'email', icon: '📧' },
    { label: 'Phone', key: 'phone', icon: '📱' },
    { label: 'Location', key: 'location', icon: '📍' },
    { label: 'LinkedIn', key: 'linkedin', icon: '🔗' },
    { label: 'Years of Experience', key: 'years_of_experience', icon: '⏱️' },
    { label: 'Current/Last Job', key: 'current_job', icon: '💼' },
    { label: 'Companies', key: 'companies', icon: '🏢' },
    { label: 'Skills', key: 'skills', icon: '⚡' },
    { label: 'Education', key: 'education', icon: '🎓' },
    { label: 'Certifications', key: 'certifications', icon: '🏆' }
  ]

  return (
    <div className="resume-table-container">
      <div className="resume-table-header">
        <h3>📋 Extracted Resume Data</h3>
        <p>Here's what I found in the resume:</p>
      </div>

      <div className="resume-table">
        {fields.map((field) => (
          <div key={field.key} className="resume-row">
            <div className="resume-field">
              <span className="field-icon">{field.icon}</span>
              <span className="field-label">{field.label}</span>
            </div>
            <div className="resume-value">{formatValue(data[field.key])}</div>
          </div>
        ))}
      </div>

      <div className="resume-table-footer">
        <p>✨ Powered by AI</p>
      </div>
    </div>
  )
}

export default ResumeTable
