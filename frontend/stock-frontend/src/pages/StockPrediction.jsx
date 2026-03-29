import React, { useState } from "react";
import { Line } from "react-chartjs-2";
import { Chart, LineController, LineElement, PointElement, LinearScale, Title, CategoryScale } from "chart.js";
import { addDays, format, parseISO, getDay } from "date-fns";
import './StockPrediction.css';

Chart.register(LineController, LineElement, PointElement, LinearScale, Title, CategoryScale);

function StockPrediction() {
  const [symbol, setSymbol] = useState("");
  const [startDate, setStartDate] = useState("");
  const [stockData, setStockData] = useState(null);
  const [predictions, setPredictions] = useState({});
  const [error, setError] = useState("");
  const [showModal, setShowModal] = useState(false);
  const [modalDate, setModalDate] = useState("");
  const [modalPrice, setModalPrice] = useState("");
  const [modalIdx, setModalIdx] = useState(null);

  // Default end date to today
  const endDate = new Date().toISOString().slice(0, 10);

  const handleFetch = async () => {
    setError("");
    setStockData(null);
    if (!symbol || !startDate) {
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

  // Prepare graph data
  let chartData = null;
  let allDates = [];
  let midIndex = 0;
  if (stockData) {
    const pastDates = Object.keys(stockData);
    midIndex = pastDates.length;
    // Future dates: same count as past, starting from tomorrow
    const lastPastDate = pastDates[pastDates.length - 1];
    let futureStart = addDays(parseISO(lastPastDate), 1);
    const futureDates = [];
    for (let i = 0; i < pastDates.length; i++) {
      futureDates.push(format(addDays(futureStart, i), "yyyy-MM-dd"));
    }
    allDates = [...pastDates, ...futureDates];

    // Data for graph: past prices, then predictions (or null)
    const graphData = [
      ...pastDates.map(date => stockData[date]?.close ?? null),
      ...futureDates.map(date => predictions[date] ?? null)
    ];

    chartData = {
      labels: allDates,
      datasets: [
        {
          label: "Close Price / Prediction",
          data: graphData,
          borderColor: "rgba(75,192,192,1)",
          backgroundColor: "rgba(75,192,192,0.2)",
          fill: true,
          pointRadius: 0,
          pointHoverRadius: 6,
          tension: 0.4,
        },
      ],
    };
  }

  // Utility to get next Friday (or same day if already Friday)
  function getNextFriday(dateStr) {
    // dateStr is in "yyyy-MM-dd"
    let date = parseISO(dateStr);
    const dayOfWeek = getDay(date); // 0=Sunday, 5=Friday
    const daysToAdd = (5 - dayOfWeek + 7) % 7; // days until next Friday
    if (daysToAdd === 0) return date; // already Friday
    return addDays(date, daysToAdd);
  }

  // Handle click on graph for future dates and submit to backend
  const handleGraphClick = (evt, _elements, chart) => {
    if (!chartData || !chart || !evt) return;

    const xPixel = evt.x;
    const yPixel = evt.y;
    const xScale = chart.scales.x;
    const yScale = chart.scales.y;
    const xValue = xScale.getValueForPixel(xPixel);
    const yValue = yScale.getValueForPixel(yPixel);
    const idx = Math.round(xValue);

    if (idx >= midIndex && idx < chartData.labels.length) {
      // Find the closest Friday to the selected date (future)
      const selectedDateISO = chartData.labels[idx]; // "yyyy-MM-dd"
      const fridayDateObj = getNextFriday(selectedDateISO);
      const fridayDate = format(fridayDateObj, "dd-MM-yyyy");
      setModalDate(fridayDate);
      setModalPrice(Math.round(yValue));
      setModalIdx(idx);
      setShowModal(true);
    }
  };

  const handleModalSubmit = async () => {
    const tomorrow = addDays(new Date(), 1);
    const lastFutureDate = chartData.labels[chartData.labels.length - 1];
    const minDate = format(tomorrow, "yyyy-MM-dd");
    const maxDate = lastFutureDate;

    // When submitting, convert back to yyyy-mm-dd for validation and to dd-mm-yyyy for backend
    const [dd, mm, yyyy] = modalDate.split("-");
    const backendDate = `${dd}-${mm}-${yyyy}`;
    const validateDate = `${yyyy}-${mm}-${dd}`;

    // Use validateDate for range checks, backendDate for submission
    if (validateDate < minDate || validateDate > maxDate) {
      alert(`Date must be between ${format(tomorrow, "dd-MM-yyyy")} and ${format(lastFutureDate, "dd-MM-yyyy")}`);
      return;
    }
    if (!modalPrice || isNaN(modalPrice) || Number(modalPrice) < 0) {
      alert("Price must be a non-negative number.");
      return;
    }

    setPredictions(prev => ({ ...prev, [modalDate]: Number(modalPrice) }));

    // Format date for backend: DD-MM-YYYY
    const token = localStorage.getItem("token");

    try {
      const response = await fetch(
        `http://localhost:5000/predictions?symbol=${symbol}`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${token}`,
          },
          body: JSON.stringify({
            predictions: { [backendDate]: Number(modalPrice) },
          }),
        }
      );
      const result = await response.json();

      // Check for backend's "message" or "error" keys
      if (result.message) {
        alert(result.message);
      } else if (result.error) {
        alert("Failed to submit prediction: " + result.error);
      } else {
        alert("Unknown response from server.");
      }
    } catch (err) {
      alert("Network error submitting prediction.");
    }
    setShowModal(false);
  };

  // Don't show prediction page if not logged in
  if (!localStorage.getItem("token")) {
    return null;
  }

  return (
    <div className="stockprediction-container">
      <h2 className="stockprediction-title">Stock Prediction</h2>
      <form
        className="stockprediction-form"
        onSubmit={e => {
          e.preventDefault();
          handleFetch();
        }}
      >
        <label>
          <input
            value={symbol}
            onChange={e => setSymbol(e.target.value.toUpperCase())}
            placeholder="Stock symbol: e.g. AAPL"
            className="stockprediction-input"
          />
        </label>
        <label>
          <input
            type="text"
            value={startDate}
            onChange={e => setStartDate(e.target.value)}
            placeholder="From (DD-MM-YYYY)"
            className="stockprediction-input"
          />
        </label>
        <span className="stockprediction-enddate">To: {endDate}</span>
        <button type="submit" className="stockprediction-button">Show Graph</button>
      </form>
      {error && <div className="stockprediction-error">{error}</div>}
      {chartData && (
        <div>
          <div className="stockprediction-chart-container">
            <Line
              data={chartData}
              options={{
                plugins: { legend: { display: false } },
                scales: { y: { beginAtZero: true } },
                onClick: (evt, elements, chart) => handleGraphClick(evt, elements, chart),
              }}
              width={900}
              height={500}
            />
          </div>
          <p className="stockprediction-info">
            Click on a blank future point to enter and submit your prediction. Good luck!
          </p>
        </div>
      )}
      {showModal && (
        <div className="stockprediction-modal-overlay">
          <div className="stockprediction-modal">
            <h3 className="stockprediction-modal-title">
              Are you sure you want to submit this prediction?
            </h3>
            <div className="stockprediction-modal-fields">
              <label>
                Date:&nbsp;
                <input
                  type="date"
                  value={
                    modalDate && modalDate.split("-").length === 3
                      ? (() => {
                          const [dd, mm, yyyy] = modalDate.split("-");
                          return `${yyyy}-${mm}-${dd}`;
                        })()
                      : ""
                  }
                  min={(() => {
                    const tomorrow = addDays(new Date(), 1);
                    return format(tomorrow, "yyyy-MM-dd");
                  })()}
                  max={(() => {
                    const lastFutureDate = chartData.labels[chartData.labels.length - 1];
                    return lastFutureDate;
                  })()}
                  onChange={e => {
                    const [yyyy, mm, dd] = e.target.value.split("-");
                    setModalDate(`${dd}-${mm}-${yyyy}`);
                  }}
                  className="stockprediction-modal-input"
                />
              </label>
              <label>
                Price:&nbsp;
                <input
                  type="number"
                  value={modalPrice}
                  onChange={e => setModalPrice(e.target.value)}
                  className="stockprediction-modal-input"
                />
              </label>
            </div>
            <div className="stockprediction-modal-actions">
              <button
                onClick={handleModalSubmit}
                className="stockprediction-modal-button"
              >
                Submit
              </button>
              <button
                onClick={() => setShowModal(false)}
                className="stockprediction-modal-button"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default StockPrediction;