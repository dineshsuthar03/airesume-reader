import React, { useState, useEffect } from 'react'
import { getAllUsers, activateUser, deactivateUser } from '../../services/api'
import './UserManagement.css'

const UserManagement = () => {
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  useEffect(() => {
    loadUsers()
  }, [])

  const loadUsers = async () => {
    setLoading(true)
    setError('')

    try {
      const response = await getAllUsers()
      setUsers(response.data?.users || [])
    } catch (err) {
      setError(
        err.response?.data?.detail || 'Failed to load users'
      )
    } finally {
      setLoading(false)
    }
  }

  const handleActivate = async (userId, username) => {
    if (!window.confirm(`Activate user "${username}"?`)) {
      return
    }

    setError('')
    setSuccess('')

    try {
      await activateUser(userId)
      setSuccess(`User "${username}" activated successfully`)
      loadUsers()
    } catch (err) {
      setError(
        err.response?.data?.detail || 'Failed to activate user'
      )
    }
  }

  const handleDeactivate = async (userId, username) => {
    if (!window.confirm(`Deactivate user "${username}"?`)) {
      return
    }

    setError('')
    setSuccess('')

    try {
      await deactivateUser(userId)
      setSuccess(`User "${username}" deactivated successfully`)
      loadUsers()
    } catch (err) {
      setError(
        err.response?.data?.detail || 'Failed to deactivate user'
      )
    }
  }

  if (loading) {
    return (
      <div className="user-management">
        <div className="loading-container">
          <div className="spinner"></div>
          <p>Loading users...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="user-management">
      <div className="user-management-header">
        <h2>User Management</h2>
        <p>Activate or deactivate user accounts</p>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {success && <div className="alert alert-success">{success}</div>}

      {!users || users.length === 0 ? (
        <div className="empty-state">
          <p>No users found</p>
        </div>
      ) : (
        <div className="users-table-container">
          <table className="users-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Username</th>
                <th>Email</th>
                <th>Role</th>
                <th>Status</th>
                <th>Created</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {users.map((user) => (
                <tr key={user.id} className={!user.is_active ? 'inactive' : ''}>
                  <td>{user.id}</td>
                  <td>
                    <strong>{user.username}</strong>
                  </td>
                  <td>{user.email}</td>
                  <td>
                    {user.is_admin ? (
                      <span className="badge badge-admin">Admin</span>
                    ) : (
                      <span className="badge badge-user">User</span>
                    )}
                  </td>
                  <td>
                    {user.is_active ? (
                      <span className="status-badge active">Active</span>
                    ) : (
                      <span className="status-badge inactive">Inactive</span>
                    )}
                  </td>
                  <td>{new Date(user.created_at).toLocaleDateString()}</td>
                  <td>
                    {user.is_admin ? (
                      <span className="text-muted">N/A</span>
                    ) : (
                      <div className="action-buttons">
                        {user.is_active ? (
                          <button
                            onClick={() => handleDeactivate(user.id, user.username)}
                            className="btn btn-sm btn-danger"
                          >
                            Deactivate
                          </button>
                        ) : (
                          <button
                            onClick={() => handleActivate(user.id, user.username)}
                            className="btn btn-sm btn-success"
                          >
                            Activate
                          </button>
                        )}
                      </div>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

export default UserManagement
