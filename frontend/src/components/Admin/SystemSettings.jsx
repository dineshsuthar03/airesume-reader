import React, { useState, useEffect } from 'react'
import { getSystemSettings, updateSystemSettings } from '../../services/api'
import './SystemSettings.css'

const SystemSettings = () => {
  const [settings, setSettings] = useState({
    active_llm_provider: 'groq',
    groq_api_key: '',
    gemini_api_key: '',
    openai_api_key: ''
  })
  const [loading, setLoading] = useState(false)
  const [loadingInitial, setLoadingInitial] = useState(true)
  const [message, setMessage] = useState({ type: '', text: '' })

  useEffect(() => {
    loadSettings()
  }, [])

  const loadSettings = async () => {
    setLoadingInitial(true)
    setMessage({ type: '', text: '' })

    try {
      const response = await getSystemSettings()
      setSettings(response.data || {
        active_llm_provider: 'groq',
        groq_api_key: '',
        gemini_api_key: '',
        openai_api_key: ''
      })
    } catch (error) {
      setMessage({
        type: 'error',
        text:
          'Failed to load settings: ' +
          (error.response?.data?.detail || error.message)
      })
    } finally {
      setLoadingInitial(false)
    }
  }

  const handleProviderChange = (e) => {
    setSettings((prev) => ({
      ...prev,
      active_llm_provider: e.target.value
    }))
  }

  const handleKeyChange = (provider, value) => {
    setSettings((prev) => ({
      ...prev,
      [`${provider}_api_key`]: value
    }))
  }

  const validateForm = () => {
    const activeProvider = settings.active_llm_provider
    const activeKey = settings[`${activeProvider}_api_key`]

    // If the active provider's key is masked (starts with ***), it means there's an existing key
    if (!activeKey || activeKey.trim() === '') {
      setMessage({
        type: 'error',
        text: `API key is required for the active provider (${activeProvider})`
      })
      return false
    }

    return true
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setMessage({ type: '', text: '' })

    if (!validateForm()) {
      return
    }

    setLoading(true)

    try {
      // Only send keys that have been changed (not masked)
      const payload = {
        active_llm_provider: settings.active_llm_provider,
        groq_api_key: settings.groq_api_key.startsWith('***')
          ? ''
          : settings.groq_api_key,
        gemini_api_key: settings.gemini_api_key.startsWith('***')
          ? ''
          : settings.gemini_api_key,
        openai_api_key: settings.openai_api_key.startsWith('***')
          ? ''
          : settings.openai_api_key
      }

      await updateSystemSettings(payload)

      setMessage({
        type: 'success',
        text: 'System settings updated successfully! New resume uploads will use the selected provider.'
      })

      // Reload settings to show masked keys
      await loadSettings()
    } catch (error) {
      setMessage({
        type: 'error',
        text:
          'Failed to update settings: ' +
          (error.response?.data?.detail || error.message)
      })
    } finally {
      setLoading(false)
    }
  }

  if (loadingInitial) {
    return (
      <div className="system-settings">
        <div className="loading-container">
          <div className="spinner"></div>
          <p>Loading settings...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="system-settings">
      <div className="settings-header">
        <h2>System Settings</h2>
        <p>
          Configure the active LLM provider and manage API keys. Only one
          provider can be active at a time.
        </p>
      </div>

      {message.text && (
        <div className={`alert alert-${message.type}`}>{message.text}</div>
      )}

      <form onSubmit={handleSubmit} className="settings-form">
        {/* LLM Provider Selection */}
        <div className="form-section">
          <h3>🤖 Active LLM Provider</h3>
          <p className="help-text">
            Select which AI model provider to use for resume parsing. Only one
            provider can be active system-wide.
          </p>

          <div className="provider-options">
            <label
              className={`provider-option ${
                settings.active_llm_provider === 'groq' ? 'active' : ''
              }`}
            >
              <input
                type="radio"
                name="provider"
                value="groq"
                checked={settings.active_llm_provider === 'groq'}
                onChange={handleProviderChange}
              />
              <div className="provider-content">
                <div className="provider-header">
                  <strong>Groq</strong>
                  <span className="badge badge-free">FREE</span>
                  <span className="badge badge-recommended">RECOMMENDED</span>
                </div>
                <p className="provider-description">
                  Ultra-fast inference with Llama models. Free tier available
                  with generous limits.
                </p>
              </div>
            </label>

            <label
              className={`provider-option ${
                settings.active_llm_provider === 'gemini' ? 'active' : ''
              }`}
            >
              <input
                type="radio"
                name="provider"
                value="gemini"
                checked={settings.active_llm_provider === 'gemini'}
                onChange={handleProviderChange}
              />
              <div className="provider-content">
                <div className="provider-header">
                  <strong>Google Gemini</strong>
                </div>
                <p className="provider-description">
                  Google's powerful generative AI model with excellent
                  reasoning capabilities.
                </p>
              </div>
            </label>

            <label
              className={`provider-option ${
                settings.active_llm_provider === 'openai' ? 'active' : ''
              }`}
            >
              <input
                type="radio"
                name="provider"
                value="openai"
                checked={settings.active_llm_provider === 'openai'}
                onChange={handleProviderChange}
              />
              <div className="provider-content">
                <div className="provider-header">
                  <strong>OpenAI</strong>
                </div>
                <p className="provider-description">
                  Industry-leading GPT models from OpenAI. Requires paid API
                  access.
                </p>
              </div>
            </label>
          </div>
        </div>

        {/* API Keys */}
        <div className="form-section">
          <h3>🔑 API Keys</h3>
          <p className="help-text">
            Provide API keys for the providers you want to use. At minimum,
            provide a key for the selected active provider. Existing keys are
            masked for security.
          </p>

          <div className="api-keys-grid">
            {/* Groq API Key */}
            <div className="form-group">
              <label htmlFor="groq-key">
                Groq API Key
                {settings.active_llm_provider === 'groq' && (
                  <span className="required">*</span>
                )}
              </label>
              <input
                id="groq-key"
                type="password"
                placeholder={
                  settings.groq_api_key && settings.groq_api_key.startsWith('***')
                    ? 'Existing key (leave blank to keep)'
                    : 'Enter Groq API key'
                }
                value={
                  settings.groq_api_key.startsWith('***')
                    ? ''
                    : settings.groq_api_key
                }
                onChange={(e) => handleKeyChange('groq', e.target.value)}
                className={
                  settings.active_llm_provider === 'groq' ? 'highlight' : ''
                }
                disabled={loading}
              />
              <small>
                Get your free API key at:{' '}
                <a
                  href="https://console.groq.com/"
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  https://console.groq.com/
                </a>
              </small>
              {settings.groq_api_key.startsWith('***') && (
                <small className="masked-info">
                  Current key: {settings.groq_api_key}
                </small>
              )}
            </div>

            {/* Gemini API Key */}
            <div className="form-group">
              <label htmlFor="gemini-key">
                Gemini API Key
                {settings.active_llm_provider === 'gemini' && (
                  <span className="required">*</span>
                )}
              </label>
              <input
                id="gemini-key"
                type="password"
                placeholder={
                  settings.gemini_api_key &&
                  settings.gemini_api_key.startsWith('***')
                    ? 'Existing key (leave blank to keep)'
                    : 'Enter Gemini API key'
                }
                value={
                  settings.gemini_api_key.startsWith('***')
                    ? ''
                    : settings.gemini_api_key
                }
                onChange={(e) => handleKeyChange('gemini', e.target.value)}
                className={
                  settings.active_llm_provider === 'gemini' ? 'highlight' : ''
                }
                disabled={loading}
              />
              <small>
                Get your API key at:{' '}
                <a
                  href="https://makersuite.google.com/app/apikey"
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  https://makersuite.google.com/app/apikey
                </a>
              </small>
              {settings.gemini_api_key.startsWith('***') && (
                <small className="masked-info">
                  Current key: {settings.gemini_api_key}
                </small>
              )}
            </div>

            {/* OpenAI API Key */}
            <div className="form-group">
              <label htmlFor="openai-key">
                OpenAI API Key
                {settings.active_llm_provider === 'openai' && (
                  <span className="required">*</span>
                )}
              </label>
              <input
                id="openai-key"
                type="password"
                placeholder={
                  settings.openai_api_key &&
                  settings.openai_api_key.startsWith('***')
                    ? 'Existing key (leave blank to keep)'
                    : 'Enter OpenAI API key'
                }
                value={
                  settings.openai_api_key.startsWith('***')
                    ? ''
                    : settings.openai_api_key
                }
                onChange={(e) => handleKeyChange('openai', e.target.value)}
                className={
                  settings.active_llm_provider === 'openai' ? 'highlight' : ''
                }
                disabled={loading}
              />
              <small>
                Get your API key at:{' '}
                <a
                  href="https://platform.openai.com/api-keys"
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  https://platform.openai.com/api-keys
                </a>
              </small>
              {settings.openai_api_key.startsWith('***') && (
                <small className="masked-info">
                  Current key: {settings.openai_api_key}
                </small>
              )}
            </div>
          </div>
        </div>

        {/* Submit Button */}
        <div className="form-actions">
          <button
            type="submit"
            disabled={loading}
            className="btn btn-primary btn-large"
          >
            {loading ? 'Saving...' : '💾 Save Settings'}
          </button>
        </div>
      </form>

      <div className="settings-info">
        <h4>ℹ️ Important Notes:</h4>
        <ul>
          <li>
            <strong>No server restart required</strong> - Changes take effect
            immediately for new resume uploads
          </li>
          <li>
            API keys are <strong>encrypted</strong> before being stored in the
            database
          </li>
          <li>
            Only one LLM provider can be active at a time (system-wide setting)
          </li>
          <li>
            You can switch providers at any time without losing existing API
            keys
          </li>
          <li>
            Groq is recommended for its free tier and fast inference speed
          </li>
        </ul>
      </div>
    </div>
  )
}

export default SystemSettings
