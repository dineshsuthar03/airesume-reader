/**
 * API Client Service
 *
 * Centralized API calls to backend with authentication handling.
 */

import axios from 'axios'

// Create axios instance
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1',
  headers: {
    'Content-Type': 'application/json'
  }
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Unauthorized - clear token and redirect to login
      localStorage.removeItem('access_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// ==================== Authentication ====================

export const register = (email, username, password) => {
  return api.post('/auth/register', { email, username, password })
}

export const login = (username, password) => {
  const formData = new FormData()
  formData.append('username', username)
  formData.append('password', password)

  return api.post('/auth/login', formData, {
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded'
    }
  })
}

export const getCurrentUser = () => {
  return api.get('/auth/me')
}

// ==================== Resume ====================

export const uploadResume = (file) => {
  const formData = new FormData()
  formData.append('file', file)

  return api.post('/resume/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

export const getResumeList = () => {
  return api.get('/resume/list')
}

export const getResume = (resumeId) => {
  return api.get(`/resume/${resumeId}`)
}

export const deleteResume = (resumeId) => {
  return api.delete(`/resume/${resumeId}`)
}

// ==================== Admin - User Management ====================

export const getAllUsers = (skip = 0, limit = 100) => {
  return api.get(`/admin/users?skip=${skip}&limit=${limit}`)
}

export const activateUser = (userId) => {
  return api.patch(`/admin/users/${userId}/activate`)
}

export const deactivateUser = (userId) => {
  return api.patch(`/admin/users/${userId}/deactivate`)
}

// ==================== Admin - System Settings ====================

export const getSystemSettings = () => {
  return api.get('/admin/settings')
}

export const updateSystemSettings = (settings) => {
  return api.post('/admin/settings', settings)
}

// ==================== Health ====================

export const healthCheck = () => {
  return api.get('/health')
}

export default api
