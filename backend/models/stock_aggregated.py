import yfinance as yf
from backend.database import db

class StockAggregated(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    stock_id = db.Column(db.Integer, db.ForeignKey("stock.id"), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    avg_high = db.Column(db.Float, nullable=False)
    avg_low = db.Column(db.Float, nullable=False)
    avg_close = db.Column(db.Float, nullable=False)
    total_volume = db.Column(db.BigInteger, nullable=False)

    stock = db.relationship("Stock", backref="aggregated_history")