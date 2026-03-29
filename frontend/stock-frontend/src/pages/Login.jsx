import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import './Login.css';

function Login({ setUsername }) {
  const [usernameInput, setUsernameInput] = useState("");
  const [passwordInput, setPasswordInput] = useState("");
  const [error, setError] = useState("");
  const navigate = useNavigate();

  // If already logged in, redirect to main page
  useEffect(() => {
    const token = localStorage.getItem("token");
    if (token) {
      navigate("/");
    }
  }, [navigate]);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError("");
    if (!usernameInput || !passwordInput) {
      setError("Please enter both username and password.");
      return;
    }
    try {
      const response = await fetch(
        "http://localhost:5000/login",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            username: usernameInput,
            password: passwordInput
          })
        }
      );
      const data = await response.json();
      if (data.access_token) {
        localStorage.setItem("token", data.access_token);
        localStorage.setItem("username", usernameInput);
        setUsername(usernameInput);
        navigate("/"); // Redirect to main page
      } else {
        setError(data.error || "Login failed.");
      }
    } catch (err) {
      setError("Network error during login.");
    }
  };

  // Don't show login form if already logged in
  if (localStorage.getItem("token")) {
    return null;
  }

  return (
    <div className="login-container">
      <form className="login-form" onSubmit={handleLogin}>
        <h2 className="login-title">Login</h2>
        <label className="login-label">
          <input
            className="login-input"
            type="text"
            value={usernameInput}
            onChange={e => setUsernameInput(e.target.value)}
            placeholder="Username"
            autoFocus
          />
        </label>
        <label className="login-label">
          <input
            className="login-input"
            type="password"
            value={passwordInput}
            onChange={e => setPasswordInput(e.target.value)}
            placeholder="Password"
          />
        </label>
        {error && <div className="login-error">{error}</div>}
        <button className="login-button" type="submit">Login</button>
      </form>
    </div>
  );
}

export default Login;