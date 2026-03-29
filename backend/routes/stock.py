from datetime import datetime, UTC, timedelta, date as date_type
from flask_restful import Resource
from flask import jsonify, request
from backend.utils.helper import Utils
#from models.users import Users
from backend.models.stock import Stock
from backend.models.stock_record import StockRecord
from backend.config import Config


# Stock API
class StockQueryAPI(Resource):
    """Stock API for fetching and adding stocks."""

    def get(self, symbol):
        """Fetch stock details by symbol."""
        stock = Stock.query.filter_by(symbol=symbol).first()
        if not stock:
            return {"error": "Stock not found"}, 404
        
        return {"id": stock.id, "symbol": stock.symbol, "name": stock.name}, 200

    def post(self):
        """Add a new stock to the system."""
        data = request.get_json()
        symbol = data.get("symbol")

        if not isinstance(symbol, str) or not symbol.strip():
            return {"error": "Stock symbol must be a non-empty string."}, 400

        stock = Stock.add_stock(symbol)
        return {"id": stock.id, "symbol": stock.symbol, "name": stock.name} , 200

# StockRecord API
class StockHistoryAPI(Resource):
    def get(self, symbol):
        """Fetch historical stock data."""
        days = request.args.get("days", Config.DEFAULT_TIME, type=int)
        if  not type(days) is int or days <= 0:
            return {"error": "incorrect format"}, 400
        
        stock_data = StockRecord.get_record_range(symbol=symbol, days=days)
        
        return {"symbol": symbol, "history": stock_data} , 200

class StockHistoryDatesAPI(Resource):
    def get(self, symbol):
        """Fetch historical stock data."""

        from_date = Utils.parse_date(request.args.get("from"), datetime.now(UTC).date() - timedelta(Config.DEFAULT_TIME))
        to_date = Utils.parse_date(request.args.get("to"), datetime.now(UTC).date())

        def is_valid_date(date):
            try:
                datetime.strptime(date, "%d-%m-%Y").date()
                return True
            except Exception as e:
                if isinstance(date, date_type):
                    return True
                return False
            
        if not (is_valid_date(from_date) or is_valid_date(to_date)) or from_date > to_date:
            return {"error": "date range is invalid."} , 400
        
        stock_data = StockRecord.get_record_range(symbol=symbol, oldest=from_date, newest=to_date)

        # Data validity check
        if "error" in stock_data:
            return stock_data , 400
        
        return {"symbol": symbol, "history": stock_data} , 200