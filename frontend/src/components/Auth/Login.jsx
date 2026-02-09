import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import './Auth.css'

const Login = () => {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const { login } = useAuth()
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      const result = await login(username, password)

      if (result.success) {
        navigate('/')
      } else {
        setError(result.error)
      }
    } catch (err) {
      setError('An unexpected error occurred')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-container">
      <div className="auth-wrapper">
        <div className="auth-card">
          <div className="auth-header">
            <h1>🤖 AI Resume Reader</h1>
            <h2>Login</h2>
            <p>Welcome back! Please login to continue.</p>
          </div>

          {error && <div className="alert alert-error">{error}</div>}

          <form onSubmit={handleSubmit} className="auth-form">
            <div className="form-group">
              <label htmlFor="username">Username</label>
              <input
                id="username"
                type="text"
                placeholder="Enter your username"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                disabled={loading}
                autoComplete="username"
              />
            </div>

            <div className="form-group">
              <label htmlFor="password">Password</label>
              <input
                id="password"
                type="password"
                placeholder="Enter your password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                disabled={loading}
                autoComplete="current-password"
              />
            </div>

            <button
              type="submit"
              className="btn btn-primary btn-block"
              disabled={loading}
            >
              {loading ? 'Logging in...' : 'Login'}
            </button>
          </form>

          <div className="auth-footer">
            <p>
              Don't have an account?{' '}
              <Link to="/register" className="auth-link">
                Register here
              </Link>
            </p>
          </div>
        </div>

        <div className="demo-credentials-card">
          <div className="demo-header">
            <h3>🔑 Demo Credentials</h3>
            <p className="demo-subtitle">Try it out with these test accounts</p>
          </div>

          <div className="credentials-section">
            <div className="credential-card admin-card">
              <div className="credential-header">
                <span className="badge badge-admin">Admin Account</span>
              </div>
              <div className="credential-body">
                <div className="credential-item">
                  <span className="credential-label">Username:</span>
                  <code className="credential-value">admin</code>
                </div>
                <div className="credential-item">
                  <span className="credential-label">Password:</span>
                  <code className="credential-value">admin123</code>
                </div>
              </div>
              <div className="credential-features">
                <p className="features-title">✨ Full Access:</p>
                <ul>
                  <li>User Management</li>
                  <li>System Settings</li>
                  <li>AI Model Configuration</li>
                  <li>API Key Management</li>
                </ul>
              </div>
            </div>

            <div className="credential-card user-card">
              <div className="credential-header">
                <span className="badge badge-user">Regular User</span>
              </div>
              <div className="credential-body">
                <div className="credential-item">
                  <span className="credential-label">Username:</span>
                  <code className="credential-value">test1</code>
                </div>
                <div className="credential-item">
                  <span className="credential-label">Password:</span>
                  <code className="credential-value">test123</code>
                </div>
              </div>
              <div className="credential-features">
                <p className="features-title">📄 Standard Features:</p>
                <ul>
                  <li>Resume Upload & Analysis</li>
                  <li>AI-Powered Chat</li>
                  <li>OCR Text Extraction</li>
                  <li>Data Export</li>
                </ul>
              </div>
            </div>
          </div>

          <div className="demo-disclaimer">
            <p className="disclaimer-icon">ℹ️</p>
            <p className="disclaimer-text">
              <strong>Note:</strong> These credentials are shared for demo and testing purposes only. 
              The actual production application will not display credentials publicly.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Login
