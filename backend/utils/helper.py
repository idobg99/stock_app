from datetime import datetime, date as date_type, UTC, timedelta
from sqlalchemy import ForeignKey
from sqlalchemy import asc, desc
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, JWTManager
import matplotlib.pyplot as plt
#import models.stock as Stock
#import models.users as Users

STOCK_CACHE  = {}  # Dictionary to cache stock symbols and IDs
USER_CACHE   = {}

class Utils:
    def parse_date(date, default):
        """parse a string to a date - if invalid use default date given"""
        try:
            return datetime.strptime(date, '%d-%m-%Y').date()
        except Exception as e:
            if isinstance(default, date_type):
                return datetime.now(UTC).date() ####why only default is datetime.datetime 
            return default

    def get_missing_range(total_old_date, total_new_date, exist_old_date, exist_new_date):
        """checks what is the area that doesnt overlap.
           dates should be datetime.date or other comparable date type"""
        
        if exist_old_date == total_old_date and exist_new_date == total_new_date:
            return []

        missing = []

        if exist_old_date > total_old_date:
            missing.append((total_old_date, exist_old_date))
            
        if exist_new_date < total_new_date:
            missing.append((exist_new_date, total_new_date))

        return missing
    
    def get_stock_id(symbol):
        """Retrieve stock ID from cache or database."""
        from backend.models.stock import Stock as Stock

        # Return cached ID
        if symbol in STOCK_CACHE:
            return STOCK_CACHE[symbol]  

        stock = Stock.query.filter_by(symbol=symbol).first()
        if not stock:
            stock = Stock.add_stock(symbol)
            
        if stock == -1:
            return stock

        # Cache the stock ID
        STOCK_CACHE[symbol] = stock.id  
        return stock.id
    
    def get_stock_symbol(stock_id):
        """Retrieve stock symbol from stock ID."""
        from backend.models.stock import Stock as Stock

        # Check cache first
        for sym, sid in STOCK_CACHE.items():
            if sid == stock_id:
                return sym

        stock = Stock.query.filter_by(id=stock_id).first()
        if not stock:
            return None

        # Cache the stock ID
        STOCK_CACHE[stock.symbol] = stock.id  
        return stock.symbol

    def get_user_id(user):
        """Retrieve user ID from cache or database."""
        from backend.models.users import Users as Users
        if not user:
            return None

        if user in USER_CACHE:
            return USER_CACHE[user]

        user = Users.query.filter_by(name=user).first()
        
        if not user:
            return None

        USER_CACHE[user.name] = user.id
        return user.id
    
    def get_username(user_id):
        """Retrieve username from user ID."""
        from backend.models.users import Users as Users
        if not user_id:
            return None

        for name, uid in USER_CACHE.items():
            if uid == user_id:
                return name

        user = Users.query.filter_by(id=user_id).first()
        
        if not user:
            return None

        USER_CACHE[user.name] = user.id
        return user.name
    
    def plot_stock_highs(stock_data):
        """Fetch stock records and plot high prices."""
        
        if not stock_data:
            print("No data available for this stock.")
            return
        
        # Extract dates and high prices
        dates = [datetime.strptime(date, "%Y-%m-%d") for date in stock_data.keys()]  # Convert string dates to datetime
        highs = [data["high"] for data in stock_data.values()]  # Extract high prices

        # Plot the data
        plt.figure(figsize=(10, 5))
        plt.plot(dates, highs, marker="o", linestyle="-", color="b", label="High Prices")

        # Formatting the graph
        plt.xlabel("Date")
        plt.ylabel("High Price")
        plt.title(f"High Prices for stock Over the Last days Days")
        plt.legend()
        plt.grid(True)
        plt.xticks(rotation=45)  

        # Show the plot
        plt.show()


