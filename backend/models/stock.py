import yfinance as yf
from backend.database import db

class Stock(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    symbol = db.Column(db.String(10), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)

    @staticmethod
    def get_history(symbol, period="1d", interval="1d"): #### keep in mind the interval parameter
        stock = yf.Ticker(symbol)
        data = stock.history(period=period,interval=interval)
        return data.reset_index().set_index("Date").to_dict(orient="index")

    @staticmethod
    def add_stock(symbol):
        stock = Stock.query.filter_by(symbol=symbol).first()

        try:
        
            # Check for existing symbol and create a new one if needed
            if not stock:
                stock_info = yf.Ticker(symbol) #query API for stock name
                if stock_info.info.get("longName") is None:
                    return -1
                stock = Stock(symbol=symbol, name=stock_info.info.get("longName"))
                db.session.add(stock)
                db.session.commit()
            db.session.refresh(stock)
            return stock
        except Exception as e:
            db.session.rollback()
            return -1
        

    def get_symbol_from_id(id):
        try:
            stock = Stock.query.filter_by(id=id).first()
            return stock.symbol
        except Exception as e:
            return {"error" : f"error because {e}"}