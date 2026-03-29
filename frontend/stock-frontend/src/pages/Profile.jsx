import React, { useEffect, useState } from "react";
import { Line } from "react-chartjs-2";
import {
  Chart,
  LineController,
  LineElement,
  PointElement,
  LinearScale,
  Title,
  CategoryScale,
} from "chart.js";
import './Profile.css';

Chart.register(
  LineController,
  LineElement,
  PointElement,
  LinearScale,
  Title,
  CategoryScale
);

const TIME_OPTIONS = [
  { label: "1W", value: "1w", days: 7 },
  { label: "1M", value: "1m", days: 30 },
  { label: "1Y", value: "1y", days: 365 },
  { label: "5Y", value: "5y", days: 1825 },
];

function Profile() {
  const username = localStorage.getItem("username");
  const [favorites, setFavorites] = useState([]);
  const [stockData, setStockData] = useState({});
  const [error, setError] = useState("");
  const [selectedRange, setSelectedRange] = useState({});

  useEffect(() => {
    async function fetchFavorites() {
      try {
        const response = await fetch(`http://localhost:5000/favorites/${username}`);
        const data = await response.json();
        console.log("Fetched favorites:", data.favorites); // <-- Add this line
        if (!response.ok) {
          setError(data.error || "Failed to fetch favorites");
          return;
        }
        setFavorites(data.favorites || []);
      } catch (err) {
        setError("Network error fetching favorites.");
      }
    }
    fetchFavorites();
  }, [username]);

  useEffect(() => {
    favorites.forEach(([symbol]) => {
      const range = selectedRange[symbol] || "1w";
      const option = TIME_OPTIONS.find(opt => opt.value === range) || TIME_OPTIONS[0];
      const endDate = new Date();
      const startDate = new Date();
      startDate.setDate(endDate.getDate() - option.days);

      // Format dates as DD-MM-YYYY
      const formatDate = (dateObj) => {
        const dd = String(dateObj.getDate()).padStart(2, '0');
        const mm = String(dateObj.getMonth() + 1).padStart(2, '0');
        const yyyy = dateObj.getFullYear();
        return `${dd}-${mm}-${yyyy}`;
      };

      const from = formatDate(startDate);
      const to = formatDate(endDate);

      fetch(
        `http://localhost:5000/stock/${symbol}/historydates?from=${from}&to=${to}`
      )
        .then(response => response.json())
        .then(data => {
          if (data.history) {
            setStockData(prev => ({
              ...prev,
              [symbol]: data.history
            }));
          }
        });
    });
    // eslint-disable-next-line
  }, [favorites, selectedRange]);

  const handleRangeChange = (symbol, value) => {
    setSelectedRange(prev => ({
      ...prev,
      [symbol]: value
    }));
  };

  return (
    <div className="profile-container">
      <h2 className="profile-title">Your Favorite Stocks</h2>
      {error && <div className="profile-error">{error}</div>}
      <div className="profile-stocks-list">
        {favorites.map(([symbol, exit_price]) => {
          const history = stockData[symbol];
          const range = selectedRange[symbol] || "1w";
          if (!history) return <div key={symbol} className="profile-stock-card">Loading {symbol}...</div>;
          const dates = Object.keys(history);
          const closes = dates.map(date => history[date].close);
          const chartData = {
            labels: dates,
            datasets: [
              {
                label: symbol,
                data: closes,
                borderColor: "rgba(75,192,192,1)",
                backgroundColor: "rgba(75,192,192,0.2)",
                fill: true,
                pointRadius: 0,
                tension: 0.4,
              },
            ],
          };
          return (
            <div key={symbol} className="profile-stock-card">
              <div style={{ display: "flex", flexDirection: "column", alignItems: "center" }}>
                <h3 className="profile-stock-title" style={{ textAlign: "center", marginBottom: "0.3rem" }}>
                  {symbol}
                </h3>
                <div style={{ color: "#FFD966", fontSize: "0.95rem", marginBottom: "0.7rem" }}>
                  Exit Price: {exit_price !== null ? exit_price : "N/A"}
                </div>
                <div className="profile-stock-chart">
                  <Line
                    data={chartData}
                    width={300}
                    height={180}
                    options={{
                      plugins: {
                        tooltip: {
                          enabled: true,
                          callbacks: {
                            label: function(context) {
                              return `${context.parsed.y}`;
                            }
                          }
                        },
                        legend: { display: false }
                      },
                      scales: { y: { beginAtZero: false } },
                      interaction: { mode: "index", intersect: false },
                    }}
                  />
                </div>
                <div className="profile-select-wrapper">
                  <select
                    className="profile-select"
                    value={range}
                    onChange={e => handleRangeChange(symbol, e.target.value)}
                  >
                    {TIME_OPTIONS.map(opt => (
                      <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                  </select>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default Profile;