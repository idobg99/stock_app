import { useEffect, useState } from "react";
import './ScoreBoard.css';

function ScoreBoard() {
  const [scores, setScores] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    async function fetchScores() {
      setError("");
      try {
        const response = await fetch("http://localhost:5000/topscores");
        const data = await response.json();
        if (!response.ok) {
          setError(data.error || "Failed to fetch top scores");
          return;
        }

        setScores(data.top_scores || []);
      } catch (err) {
        setError("Network error fetching top scores.");
      }
    }
    fetchScores();
  }, []);

  return (
    <div className="scoreboard-container" style={{
      display: "flex",
      flexDirection: "column",
      alignItems: "center",
      justifyContent: "center",
      minHeight: "80vh",
      width: "100%",
      boxSizing: "border-box"
    }}>
      <div className="scoreboard-content" style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        marginLeft: "180px"
      }}>
        <h2 className="scoreboard-title">
          Scoreboard
        </h2>
        {error && <div className="scoreboard-error">{error}</div>}
        <table className="scoreboard-table">
          <thead>
            <tr style={{ background: "rgba(51,51,51,0.7)", color: "#fff" }}>
              <th style={{ padding: "18px 36px", borderRadius: "18px 0 0 0" }}>Rank</th>
              <th style={{ padding: "18px 36px" }}>Username</th>
              <th style={{ padding: "18px 36px", borderRadius: "0 18px 0 0" }}>Score</th>
            </tr>
          </thead>
          <tbody>
            {scores.length === 0 && (
              <tr>
                <td colSpan={3} style={{ textAlign: "center", padding: "2rem", color: "#fff" }}>No scores yet.</td>
              </tr>
            )}
            {scores.map((user, idx) => (
              <tr key={user.user_id}>
                <td>{idx + 1}</td>
                <td>{user.username}</td>
                <td>{Math.round(user.score)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default ScoreBoard;