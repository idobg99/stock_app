from datetime import datetime, UTC, timedelta
from flask_restful import Resource
from flask import jsonify, request
from backend.utils.helper import Utils
#from models.users import Users
#from models.stock import Stock
#from models.stock_record import StockRecord
from backend.models.user_predictions import UserPrediction
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, JWTManager
from backend.config import Config
import json

# All stock predictions API
class AllPredictionsAPI(Resource):
    def get(self, symbol):

        dates = request.args.get("dates")

        if not symbol:
            return {"error" : "no stock specified"}, 400

        try:
            if dates:
                dates = [datetime.strptime(date, '%d-%m-%Y').date() for date in dates.split(",")]
        except Exception as e:
            return {"error" : "one or several dates is not in the correct format. try DD-MM-YYYY"}, 400

        return UserPrediction.get_prediction(symbol=symbol,dates=dates)

# Predictions API
class PredictionAPI(Resource):

    @jwt_required()
    def get(self):
        """return the predictions for specific weeks for a stock for a spescific user"""
        
        symbol = request.args.get("symbol")
        dates = request.args.get("dates")

        if not symbol: # add check if there is no date return all predictions
            return {"error" : "stock symbol is missing"}, 400

        try:
            if dates:
                dates = [datetime.strptime(date, '%d-%m-%Y').date() for date in dates.split(",")]
        except Exception as e:
            return {"error" : "one or several dates is not in the correct format. try DD-MM-YYYY"}, 400
        
        username = get_jwt_identity()

        # Get stock prediction
        return UserPrediction.get_prediction(symbol, username, dates)

    @jwt_required()
    def post(self):
        """insert to DB new predictions for a user"""

        symbol = request.args.get("symbol")
        data = request.get_json()

        # Chack input
        if not symbol or not "predictions" in data: # predictions should be {..."predictions" : {"1-1-1" : "100" , "date" : "price"...}...}
            return {"error" : "stock symbol or predictions are missing"}, 400
        
        try:
            # Validate prediction input and convert to {datetime.date : price}
            predictions = data["predictions"]

            if isinstance(predictions, str):
                predictions = json.loads(predictions)

            predictions = {datetime.strptime(k, '%d-%m-%Y').date() : int(float(v)) for k,v in predictions.items()}

        except Exception as e:
            return {"error" : f"an error occured during parsing of data because: {e}"}, 400

        username = get_jwt_identity()

        return UserPrediction.add_prediction(username, symbol, predictions)