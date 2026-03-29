import React, { useState } from "react";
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
import './AllStocks.css';

Chart.register(
  LineController,
  LineElement,
  PointElement,
  LinearScale,
  Title,
  CategoryScale
);

function AllStocks() {
  const [symbol, setSymbol] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [stockData, setStockData] = useState(null);
  const [error, setError] = useState("");
  const username = localStorage.getItem("username");

  const handleFetch = async () => {
    setError("");
    setStockData(null);
    if (!symbol || !startDate || !endDate) {
      setError("Please fill in all fields.");
      return;
    }
    try {
      const response = await fetch(
        `http://localhost:5000/stock/${symbol}/historydates?from=${startDate}&to=${endDate}`
      );
      const data = await response.json();
      if (!response.ok) {
        setError(data.error || "Failed to fetch stock data");
        return;
      }
      setStockData(data.history || data);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") {
      handleFetch();
    }
  };

  const handleAddToFavorites = async () => {
    if (!username || !symbol) return;
    try {
      const response = await fetch(
        `http://localhost:5000/favorites/${username}`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ stock_symbol: symbol, exit_price: -1 }) // <-- HERE NEED TO ADD EXIT PRICE OPTION LATER
        }
      );
      const data = await response.json();
      if (response.ok) {
        alert(`${symbol} added to favorites!`);
      } else {
        alert(data.error || "Failed to add to favorites.");
      }
    } catch (err) {
      alert("Network error adding to favorites.");
    }
  };

  let chartData = null;
  if (stockData) {
    const dates = Object.keys(stockData);
    const closes = dates.map((date) => stockData[date].close); 
    chartData = {
      labels: dates,
      datasets: [
        {
          label: "Close Price",
          data: closes,
          borderColor: "rgba(75,192,192,1)",
          backgroundColor: "rgba(75,192,192,0.2)",
          fill: true,
          pointRadius: 0,
          pointHoverRadius: 7,
          tension: 0.4,
        },
      ],
    };
  }

  return (
    <div className="allstocks-container">
      <h2 className="allstocks-title">All Stocks</h2>
      <form
        className="allstocks-form"
        onKeyDown={handleKeyDown}
        tabIndex={0}
        onSubmit={e => {
          e.preventDefault();
          handleFetch();
        }}
      >
        <label>
          <input
            className="allstocks-input"
            value={symbol}
            onChange={(e) => setSymbol(e.target.value.toUpperCase())}
            placeholder="Stock Symbol: e.g. AAPL"
          />
        </label>
        <label>
          <input
            className="allstocks-input"
            type="text"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            placeholder="From (DD-MM-YYYY)"
          />
        </label>
        <label>
          <input
            className="allstocks-input"
            type="text"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
            placeholder="To (DD-MM-YYYY)"
          />
        </label>
        <button className="allstocks-button" type="submit">
          Fetch
        </button>
      </form>
      <div>
        {error && <div className="allstocks-error">{error}</div>}
        {chartData ? (
          <div>
            <h2 className="allstocks-subtitle">Stock Data for {symbol}</h2>
            <div className="allstocks-chart-container">
              <Line
                data={chartData}
                width={800}
                height={420}
                options={{
                  plugins: {
                    tooltip: {
                      enabled: true,
                      callbacks: {
                        label: function(context) {
                          return `Price: ${context.parsed.y}`;
                        }
                      }
                    },
                    legend: { display: false }
                  },
                  scales: { y: { beginAtZero: true } },
                  interaction: { mode: "index", intersect: false },
                  hover: { mode: "index", intersect: false },
                }}
              />
            </div>
            {username && (
              <div style={{ display: "flex", justifyContent: "center", width: "100%" }}>
                <button
                  className="allstocks-button"
                  style={{ marginTop: "1rem" }}
                  onClick={handleAddToFavorites}
                >
                  Add to Favorites
                </button>
              </div>
            )}
          </div>
        ) : (
          <p className="allstocks-info">Enter a stock symbol and date range to view data.</p>
        )}
      </div>
    </div>
  );
}

export default AllStocks;