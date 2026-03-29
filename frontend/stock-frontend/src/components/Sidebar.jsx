import React, { useState } from "react";
import { Link, useLocation } from "react-router-dom";

const SIDEBAR_WIDTH = 250;

// Use a paler gold color, close to white
const ACTIVE_COLOR = "#FFF7CC"; // very pale gold

function Sidebar({ visible, setVisible }) {
  const isLoggedIn = !!localStorage.getItem("token");
  const location = useLocation();

  // Helper to check if a path is active
  const isActive = (path) => location.pathname === path;

  return (
    <>
      {/* Hamburger menu button (always rendered, slides with sidebar) */}
      <button
        onClick={() => setVisible(!visible)}
        style={{
          position: "fixed",
          top: 40,
          // Move the button just outside the sidebar when open, not at the full width
          left: visible ? SIDEBAR_WIDTH - 60 : 0,
          zIndex: 1101,
          background: "none",
          border: "none",
          cursor: "pointer",
          fontSize: "1.18rem",
          color: "#fff",
          transition: "left 0.3s cubic-bezier(.4,0,.2,1)",
          outline: "none",
        }}
        aria-label="Toggle sidebar"
        tabIndex={0}
        onMouseDown={(e) => e.preventDefault()}
      >
        ☰
      </button>
      {/* Sidebar itself, slides in/out */}
      <div
        style={{
          width: `${SIDEBAR_WIDTH}px`,
          background: "#333",
          color: "#fff",
          height: "100vh",
          padding: "1rem",
          boxSizing: "border-box",
          position: "fixed",
          top: 0,
          left: 0,
          zIndex: 1100,
          transform: visible ? "translateX(0)" : `translateX(-100%)`,
          transition: "transform 0.3s cubic-bezier(.4,0,.2,1)",
          display: "flex",
          flexDirection: "column",
        }}
      >
        <ul style={{ listStyle: "none", padding: 0, marginTop: "40px" }}>
          <li>
            <Link
              to="/"
              style={{
                color: isActive("/") ? ACTIVE_COLOR : "#fff",
                textDecoration: "none",
                fontSize: "1.25rem",
                fontWeight: isActive("/") ? "bold" : "normal",
              }}
            >
              Main
            </Link>
          </li>
          <li>
            <Link
              to="/stocks"
              style={{
                color: isActive("/stocks") ? ACTIVE_COLOR : "#fff",
                textDecoration: "none",
                fontSize: "1.25rem",
                fontWeight: isActive("/stocks") ? "bold" : "normal",
              }}
            >
              All Stocks
            </Link>
          </li>
          {isLoggedIn && (
            <li>
              <Link
                to="/predict"
                style={{
                  color: isActive("/predict") ? ACTIVE_COLOR : "#fff",
                  textDecoration: "none",
                  fontSize: "1.25rem",
                  fontWeight: isActive("/predict") ? "bold" : "normal",
                }}
              >
                Stock Prediction
              </Link>
            </li>
          )}
          <li>
            <Link
              to="/scoreboard"
              style={{
                color: isActive("/scoreboard") ? ACTIVE_COLOR : "#fff",
                textDecoration: "none",
                fontSize: "1.25rem",
                fontWeight: isActive("/scoreboard") ? "bold" : "normal",
              }}
            >
              Score Board
            </Link>
          </li>
          {isLoggedIn && (
            <li>
              <Link
                to="/profile"
                style={{
                  color: isActive("/profile") ? ACTIVE_COLOR : "#fff",
                  textDecoration: "none",
                  fontSize: "1.25rem",
                  fontWeight: isActive("/profile") ? "bold" : "normal",
                }}
              >
                My Profile
              </Link>
            </li>
          )}
        </ul>
      </div>
    </>
  );
}

export default Sidebar;