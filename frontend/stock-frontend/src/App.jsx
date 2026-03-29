import { BrowserRouter as Router, Routes, Route, Link } from "react-router-dom";
import { useState, useEffect } from "react";
import Sidebar from "./components/Sidebar";
import Main from "./pages/Main";
import AllStocks from "./pages/AllStocks";
import Login from "./pages/Login";
import StockPrediction from "./pages/StockPrediction";
import ScoreBoard from "./pages/ScoreBoard";
import Profile from "./pages/Profile";

const SIDEBAR_WIDTH = 250; // make sidebar even wider

function App() {
  const [username, setUsername] = useState(null);
  const [sidebarVisible, setSidebarVisible] = useState(false); // default: closed

  useEffect(() => {
    const storedUser = localStorage.getItem("username");
    if (storedUser) setUsername(storedUser);
  }, []);

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("username");
    setUsername(null);
  };

  return (
    <Router>
      <div>
        <div
          style={{
            position: "fixed",
            top: 0,
            left: 0,
            right: 0,
            zIndex: 2000,
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            padding: "0 32px",
            height: "40px", // thinner top bar
            background: "#222",
            boxShadow: "0 2px 8px rgba(0,0,0,0.08)",
          }}
        >
          <div style={{ pointerEvents: "auto", marginLeft: "0px" }}>
            {username && (
              <span
                style={{
                  color: "#fff",
                  background: "transparent",
                  fontSize: "1rem",
                  fontWeight: "bold",
                }}
              >
                {`Welcome ${username}`}
              </span>
            )}
          </div>
          <div style={{ pointerEvents: "auto" }}>
            {username ? (
              <button
                onClick={handleLogout}
                style={{
                  color: "#fff",
                  background: "#444",
                  padding: "2px 14px", // shorter height
                  borderRadius: "20px",
                  fontSize: "1rem",
                  opacity: 0.85,
                  boxShadow: "0 2px 8px rgba(0,0,0,0.08)",
                  border: "none",
                  cursor: "pointer",
                  marginTop: "4px", // add a tiny top margin
                }}
              >
                Logout
              </button>
            ) : (
              <Link
                to="/login"
                style={{
                  color: "#fff",
                  background: "#444",
                  padding: "2px 14px",
                  borderRadius: "20px",
                  textDecoration: "none",
                  fontSize: "1rem",
                  opacity: 0.85,
                  boxShadow: "0 2px 8px rgba(0,0,0,0.08)",
                  marginTop: "4px", 
                }}
              >
                Login
              </Link>
            )}
          </div>
        </div>
        <Sidebar visible={sidebarVisible} setVisible={setSidebarVisible} />
        <div
          style={{
            marginLeft: sidebarVisible ? `${SIDEBAR_WIDTH}px` : "140px", // adjust main content margin based on sidebar state
            padding: "2rem",
            marginTop: "40px",
            transition: "margin-left 0.3s",
          }}
        >
          <Routes>
            <Route path="/" element={<Main />} />
            <Route path="/stocks" element={<AllStocks />} />
            <Route path="/login" element={<Login setUsername={setUsername} />} />
            <Route path="/predict" element={<StockPrediction />} />
            <Route path="/scoreboard" element={<ScoreBoard />} />
            <Route path="/profile" element={<Profile />} />
          </Routes>
        </div>
      </div>
    </Router>
  );
}

export default App;