import yfinance as yf
from yfinance.exceptions import YFRateLimitError
from backend.database import db
from backend.models.stock import Stock as Stock
from backend.models.stock_aggregated import StockAggregated as StockAggregated
from datetime import datetime, UTC, timedelta
from backend.config import Config as config
from sqlalchemy import asc, desc
from backend.utils.helper import Utils

#import requests, sys

class StockRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)                                 # Records Id
    stock_id = db.Column(db.Integer, db.ForeignKey("stock.id"), nullable=False)  # Stock Id
    date = db.Column(db.DateTime, nullable=False)                                # Date of the record
    high = db.Column(db.Float, nullable=False)                                   # Highest price for the stock at date
    low = db.Column(db.Float, nullable=False)                                    # Lowest price for the stock at date
    close = db.Column(db.Float, nullable=False)                                  # Closing price for the stock at date
    volume = db.Column(db.BigInteger, nullable=False)                            # amount of transaction at this date
    stock = db.relationship("Stock", backref="history")                          # Relationship to Stock table

    PRICE_CACHE = {} # Cache for the price at a date requests

    def add_cloumns(columns):
        pass

    @staticmethod
    def insert_rec_to_DB(records, stock_id):
        """insert the stock records to the DB. records is a dictionary with key=date and val=stock_data"""

        #DATA = 1 #### change 0 and 1 to this
        #KEY = 0

        for rec in records.items():
            try:
                record = StockRecord(stock_id=stock_id, date=rec[0].to_pydatetime(), high=rec[1]["High"], low=rec[1]["Low"],
                            close=rec[1]["Close"],volume=rec[1]["Volume"])
                db.session.add(record)
            except Exception as e:
                print(f"Couldnt log record because exception: {e}")
                
        db.session.commit()
        
    @staticmethod
    def clean_up(symbol=None):
        try:
            if symbol: # Clean up a specific stock
           
                # Transfer all to the aggregated table
                stock = Stock.query.filter_by(symbol=symbol).first()
                if stock:
                    stock_id = stock.id
                    cutoff_date = datetime.now(UTC).date() - timedelta(days=config.DEFAULT_TIME)

                    old_records = StockRecord.query.filter(
                        StockRecord.stock_id == stock_id,  
                        StockRecord.date < cutoff_date  
                    ).order_by(StockRecord.date).all()

                    StockRecord.archive_old_data(old_records)
                    StockRecord.delete_old_stock_data(stock_id)

                    return {"result" : "Success" , "error" : None}
                    
                else:
                    return {"result" : "Fail" , "error" : "no stock with this symbol found"}
                
           
            
            else: # Clean up all stocks
                cutoff_date = datetime.now(UTC).date() - timedelta(days=config.DEFAULT_TIME)
                ids = db.session.query(Stock.id).all()

                for stock_id in ids:
                    old_records = StockRecord.query.filter(
                        StockRecord.stock_id == stock_id[0],  
                        StockRecord.date < cutoff_date  
                    ).order_by(StockRecord.date).all()
                    
                    StockRecord.archive_old_data(old_records)
                    StockRecord.delete_old_stock_data(stock_id[0])
                    
                return {"message" : "Success" , "error" : None}
                    
        except Exception as e:
            return {"message" : "Fail" , "error" : f"error in cleanup: {e}"}

    @staticmethod
    def archive_old_data(old_records):

        # Data dict
        aggregated_data = {}

        # Group records weekly
        for record in old_records:
            year_week = record.date.strftime("%Y-%W")  # Group by week (YYYY-WeekNumber)
            if year_week not in aggregated_data:
                aggregated_data[year_week] = {
                    "stock_id": record.stock_id,
                    "highs": [],
                    "lows": [],
                    "closes": [],
                    "volumes": [],
                    "date": record.date  # Store one reference date per week
                }

            aggregated_data[year_week]["highs"].append(record.high)
            aggregated_data[year_week]["lows"].append(record.low)
            aggregated_data[year_week]["closes"].append(record.close)
            aggregated_data[year_week]["volumes"].append(record.volume)

        # Insert aggregated records into StockAggregated
        for week, data in aggregated_data.items():
            avg_high = sum(data["highs"]) / len(data["highs"])
            avg_low = sum(data["lows"]) / len(data["lows"])
            avg_close = sum(data["closes"]) / len(data["closes"])
            total_volume = sum(data["volumes"])

            aggregated_entry = StockAggregated(
                stock_id=data["stock_id"],
                date=data["date"],  # Store reference date for this week
                avg_high=avg_high,
                avg_low=avg_low,
                avg_close=avg_close,
                total_volume=total_volume
            )
            db.session.add(aggregated_entry)

        db.session.commit()  

    @staticmethod
    def delete_old_stock_data(stock_id):
        """Deletes all StockRecord data older than 60 days for the given stock symbol."""
    
        cutoff_date = datetime.now(UTC).date() - timedelta(days=config.DEFAULT_TIME)

        # Delete records older than 60 days for this stock
        deleted_count = StockRecord.query.filter(
            StockRecord.stock_id == stock_id,
            StockRecord.date < cutoff_date
        ).delete()

        db.session.commit()  # Commit changes
        print(f"Deleted {deleted_count} old records for stock {stock_id}.")
        return True

    @staticmethod
    def get_record_range(symbol, oldest=None, newest=None, days=None, explicit=False):

        ### MAYBE CHANGE TO TAKE RECORDS ONLY DAILY AND NOT AGGREGATE
        
        # Returns fetched stock history from yfinance without inserting to DB
        if explicit is True:
            stock = yf.Ticker(symbol)
            days = (datetime.now(UTC).date() - r[0]).days
            records = stock.history(period="{}d".format(days)).reset_index().set_index("Date").to_dict(orient="index")
            recs_return = {}
                    
            for date , val in records.items():
                if date.date() < newest:
                    recs_return[date] = val

            return recs_return
        
        # Handles the days parameter
        if oldest is None:
            if days is None:
                oldest = datetime.now(UTC).date() - timedelta(days=config.DEFAULT_TIME)
            else:
                oldest = datetime.now(UTC).date() - timedelta(days=days)
        if newest is None:
            newest = datetime.now(UTC).date()

        stock_id = Utils.get_stock_id(symbol)

        newest_rec = (
                    db.session.query(StockRecord.date.label("date"))
                    .filter(StockRecord.stock_id == stock_id)
                    .union(
                        db.session.query(StockAggregated.date.label("date"))
                        .filter(StockAggregated.stock_id == stock_id)
                    )
                    .order_by(desc("date"))  # Order by the date from both tables
                    .first()
                )
        
        oldest_rec = (
                    db.session.query(StockRecord.date.label("date"))
                    .filter(StockRecord.stock_id == stock_id)
                    .union(
                        db.session.query(StockAggregated.date.label("date"))
                        .filter(StockAggregated.stock_id == stock_id)
                    )
                    .order_by(asc("date"))  # Order by the date from both tables (asc)
                    .first()
                )

        if newest_rec and oldest_rec:

            total_old_date = min(oldest_rec.date.date(), oldest)
            total_new_date = max(newest_rec.date.date(), newest)

            missing_range = Utils.get_missing_range(total_old_date, total_new_date, oldest_rec.date.date(), newest_rec.date.date())
            
        else:
            missing_range = [(oldest, newest)]

        stock_yf = yf.Ticker(symbol)

        for r in missing_range:
            # Add to DB the date range
            
            start_date = r[0].strftime("%Y-%m-%d")
            end_date = r[1].strftime("%Y-%m-%d")

            try:
                rec_to_insert = stock_yf.history(start=start_date, end=end_date).reset_index().set_index("Date").to_dict(orient="index")
            except Exception as e:
                return {"error": str(e)} # Handle yfinance errors

            StockRecord.insert_rec_to_DB(rec_to_insert, stock_id)

        #if isinstance(oldest, datetime.date) and not isinstance(oldest, datetime):
        oldest = datetime.combine(oldest, datetime.min.time())
        #if isinstance(newest, datetime.date) and not isinstance(newest, datetime):
        newest = datetime.combine(newest, datetime.max.time())

       
        # Fetch records from DB
        records = (
            db.session.query(
                StockRecord.date.label("date"),
                StockRecord.high.label("high"),
                StockRecord.low.label("low"),
                StockRecord.close.label("close"),
                StockRecord.volume.label("volume"),
            )
            .filter(StockRecord.stock_id == stock_id)
            .filter(StockRecord.date.between(oldest, newest))
            .union(
                db.session.query(
                    StockAggregated.date.label("date"),
                    StockAggregated.avg_high.label("high"),
                    StockAggregated.avg_low.label("low"),
                    StockAggregated.avg_close.label("close"),
                    StockAggregated.total_volume.label("volume"),
                )
                .filter(StockAggregated.stock_id == stock_id)
                .filter(StockAggregated.date.between(oldest, newest))
            )
            .order_by(asc("date"))
            .all()
        )


        # Convert data into dictionary format
        stock_data = {}

        for record in records:
            stock_data[record.date.strftime("%Y-%m-%d")] = {
                "high": record.high, 
                "low": record.low,
                "close": record.close,
                "volume": record.volume,
            }


        # Temporarily here - need to be when DB is full
        #StockRecord.clean_up()

        # Check if data is valid
        if stock_data == {} or "error" in stock_data:
            return {"error" : "could not fetch data for this stock"}
        
        return stock_data  

    # Get records for requested time directly from yfinance
    @staticmethod
    def get_record_explicit(symbol,days=config.DEFAULT_TIME):
        try:
            stock = yf.Ticker(symbol)
            return stock.history(period=f"{days}d")
        except Exception as e:
            return {"error" : e}
        
    @staticmethod
    def get_stock_price_at_date(stock, date):
        """date is format datetime.date and stock can be either stock_id or symbol"""

        stock_id = Utils.get_stock_id(stock) if isinstance(stock, str) else stock
        symbol = stock if isinstance(stock, str) else Stock.get_symbol_from_id(stock)

        try:
            # Check if cached already and return the price
            if (stock_id,date) in StockRecord.PRICE_CACHE.keys():
                return StockRecord.PRICE_CACHE[(stock_id,date)]
        
            stock = StockRecord.query.filter_by(stock_id=stock_id, date=date).first()

            # Stock price is in DB
            if stock:
                # Get stock price from the DB
                price = stock.close
            else:
                # Stock record is not in the DB - fetch from yfinance
                #symbol = Stock.get_symbol_from_id(stock_id)
                stock = yf.Ticker(symbol)
                stock_rec = stock.history(start=(date - timedelta(days=1)).strftime("%Y-%m-%d"), 
                                         end=date.strftime("%Y-%m-%d")).reset_index().set_index("Date").to_dict(orient="index")
                
                price = [val for date_key,val in stock_rec.items()][0]['Close'] 
                
            # Add to chache and return price
            StockRecord.PRICE_CACHE[(stock_id,date)] = price
            return price

        except Exception as e:
            return {"error" : f"error occured because: {e}"}