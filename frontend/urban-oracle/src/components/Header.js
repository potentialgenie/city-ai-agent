import React from 'react';
import { NavLink } from 'react-router-dom';
import '../App.css'; // Import the CSS

export default function Header() {
  return (
    <nav className="header">
      <div className="header-logo">
        <img src="https://www.google.com/images/branding/googlelogo/1x/googlelogo_color_272x92dp.png" alt="Google Cloud" />
        <span className="header-logo-text">| Urban Oracle</span>
      </div>
      <div className="header-nav">
        <NavLink to="/" className={({ isActive }) => isActive ? "active" : ""}>Dashboard</NavLink>
        <NavLink to="/report" className={({ isActive }) => isActive ? "active" : ""}>Report an Incident</NavLink>
      </div>
    </nav>
  );
}