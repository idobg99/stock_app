import yfinance as yf
from backend.database import db
from backend.utils.helper import Utils
from datetime import datetime, UTC, timedelta
from backend.models.stock_record import StockRecord
from backend.models.users import Users
from backend.models.users_score import UsersScore
from backend.config import Config


class UserPrediction(db.Model):
    id = db.Column(db.Integer, primary_key=True)                                # Prediction Id
    stock_id = db.Column(db.Integer, db.ForeignKey("stock.id"), nullable=False) # Stock Id
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)  # User Id
    date_inserted = db.Column(db.DateTime, nullable=False)                      # Date that the prediction inserted
    date_predict = db.Column(db.DateTime, nullable=False)                       # Date predicted - ONLY FRIDAY IS CALCULATED
    predicted_price = db.Column(db.Float, nullable=False)                       # The predicted price
    #confidence_score = db.Column(db.Float, nullable=True)                      # Confidence level of the user - more gives more points or more penalty
    original_price = db.Column(db.Float, nullable=False) # original stock price at the date_inserted
    rate_accuracy = db.Column(db.Integer, nullable=False) # Flag for if prediction already rated

    stock = db.relationship("Stock", backref="predictions")

    # Add a user prediction to the DB
    @staticmethod
    def add_prediction(username, symbol, predictions):

        #prdictions = {datetime.date : "price" , datetime.date : price} (need to parse in the api request)
        #validate input
        if not username or not symbol or not predictions:
            return {"message" : "input is not valid"}, 400

        # Check if user exist
        user_id = Utils.get_user_id(username)
        stock_id = Utils.get_stock_id(symbol)

        if not user_id:
            return {"message" : "no such user exist"}, 404

        # Validate id day is friday
        try:
            # Check for every date if its a friday
            dates = []
            for date, val in predictions.items():
                if not date.weekday() == 4:
                    return {"error" : f"{date.strftime('%d-%m-%Y')} is not a friday"}, 400
                dates.append(date)

            dates = [datetime.combine(d, datetime.min.time()) for d in dates]

            # Check if some prediction already exsit
            existing_pred = UserPrediction.query.filter(UserPrediction.user_id == user_id, UserPrediction.stock_id == stock_id,
                                                        UserPrediction.date_predict.in_(dates)).first()
            
            if existing_pred:
                return {"error" : f"there is already an existing prediciton at the date : {existing_pred.date_predict}"}

            

            # Insert into DB
            bulk_data = []
            for pred_date, pred_price in predictions.items():

                #print(f"THISididid: {stock_id} , {user_id} , {datetime.now(UTC).date()} , {type(pred_date)} , {pred_price}")

                bulk_data.append(UserPrediction(stock_id = stock_id, user_id = user_id, date_inserted = datetime.now(UTC).date(),
                                date_predict=pred_date, predicted_price=pred_price,
                                original_price=StockRecord.get_stock_price_at_date(symbol,datetime.now(UTC).date()), rate_accuracy = -1))

            db.session.add_all(bulk_data)
            db.session.commit()

        except Exception as e:
            db.session.rollback()
            return {"error" : f"an error occured during insertion because: {e}"}, 400

        return {"message" : "predictions added successfuly to the DB"}, 200

    @staticmethod
    def get_prediction(symbol, username=None, dates=None):
        # Check input validity
        if not symbol:
            return {"message" : "input is invalid"}

        user_id = Utils.get_user_id(username)
        stock_id = Utils.get_stock_id(symbol)

        if not user_id and username:
            return {"message" : "user does not exist"}, 400

        # Validate date format
        try:
            if not dates:
                if not username:
                    predictions = UserPrediction.query.filter(UserPrediction.stock_id==stock_id).all()
                else:  
                    predictions = UserPrediction.query.filter(UserPrediction.user_id==user_id, UserPrediction.stock_id==stock_id).all()
            else:
                dates = [datetime.combine(d, datetime.min.time()) for d in dates]
                if not username:
                    predictions = UserPrediction.query.filter(UserPrediction.stock_id==stock_id,
                                                      UserPrediction.date_predict.in_(dates)).all()
                else:
                    predictions = UserPrediction.query.filter(UserPrediction.user_id==user_id, UserPrediction.stock_id==stock_id,
                                                      UserPrediction.date_predict.in_(dates)).all()

        except Exception as e:
            return {"error" : f"could not find in DB the predictions because exception : {e}"}, 400

        if not predictions:
            return {"message" : "no prediction for this date"}, 400

        return {"username" : username, "stock" : symbol , "predictions"  : 
                                    [{pred.date_predict.strftime("%d-%m-%Y") : pred.predicted_price} for pred in predictions]}, 200

    ##########################################
    # Run weekley to rate all prediction for this day
    def rate_users(all_predictions=False):
        users = Users.query.all()
        for user in users:
            UserPrediction.rate_user(user.name, all_predictions)
    ##########################################

    @staticmethod
    def rate_user(username, all_predictions=False):
        #take all predicrions for the user up to this date
        #take for each prediction the stock price at their date
        #rate as per scoring formula (how many points to add\reduce)
        #update to each user the score in the Users table

        # Take predictions from the last 3 days - predictions is only for fridays 
        # and service for rating runs every saturday
        # this rating function is only for regular services
        # for manual rating of all predictions use all_predictions=True

        results = []
        user_score = 0
        user_id = Utils.get_user_id(username)
        if not all_predictions:
            predictions = UserPrediction.query.filter(UserPrediction.user_id == user_id, 
                                                      datetime.now(UTC).date() - timedelta(days=3) <= UserPrediction.date_predict,
                                                      UserPrediction.date_predict <= datetime.now(UTC).date()).all()
        else:
            predictions = UserPrediction.query.filter(UserPrediction.user_id == user_id,
                                                      UserPrediction.date_predict <= datetime.now(UTC).date()).all()
       
        for pred in predictions:
           
            # Calculate score and add to total score
            score , accuracy = UserPrediction.rate_prediction(pred)
            user_score += score

            # Update the accuracy for this prediction
            pred.rate_accuracy = accuracy if not accuracy is None else -1

            results.append((score, accuracy))
            
        if all_predictions:
             UsersScore.update_score(user_id, user_score, add=False)     
        else:
            UsersScore.update_score(user_id, user_score, add=True)      
        db.session.commit()

        return results


    def rate_user_at_date(username, date):
        """determine the total score from the predictions for {date} for user with name {username}"""
        pass

    @staticmethod
    def rate_prediction(prediction):
        """rate prediction (prediction DB object) based on current scoring system. returns (score, accuracy)"""

        try:
            current_date = prediction.date_predict # the date that is predicted (NOT the date that the prediction was inserted)
            predicted_price = prediction.predicted_price
            original_price = prediction.original_price
            stock_id = prediction.stock_id
            current_price = StockRecord.get_stock_price_at_date(stock_id, current_date)

            #print(f"CURRENT PRICE: {current_price} , PREDICTED_PRICE: {predicted_price}")

            gap = abs(current_price - predicted_price)
            mm = abs(current_price - original_price) # market movement

            error = min(1 , gap / mm)
            accuracy = 1 - error

            if accuracy == 0:
                score = max(-1, 1 - gap / mm) * Config.PENALTY_CONSTANT # take up to 1 deviation from the mm multiply by constant = 50 
            else:
                score = accuracy * Config.REWARD_CONSTANT

            return score , accuracy
        except Exception as e:
            print(e)
            return 0 , 0 
        
        
