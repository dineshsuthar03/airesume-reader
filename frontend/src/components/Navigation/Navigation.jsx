import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import './Navigation.css'

const Navigation = () => {
  const { user, logout, isAdmin } = useAuth()
  const location = useLocation()

  const isActive = (path) => location.pathname === path

  return (
    <nav className="navbar">
      <div className="navbar-content">
        <Link to="/" className="navbar-brand">
          🤖 AI Resume Reader
        </Link>

        <div className="navbar-menu">
          <Link
            to="/"
            className={`navbar-link ${isActive('/') ? 'active' : ''}`}
          >
            Chat
          </Link>

          {isAdmin && (
            <Link
              to="/admin"
              className={`navbar-link ${isActive('/admin') ? 'active' : ''}`}
            >
              Admin Panel
            </Link>
          )}
        </div>

        <div className="navbar-user">
          <div className="navbar-user-info">
            <span className="navbar-username">{user?.username}</span>
            {isAdmin && <span className="navbar-role">ADMIN</span>}
          </div>
          <button onClick={logout} className="btn-logout">
            Logout
          </button>
        </div>
      </div>
    </nav>
  )
}

export default Navigation
