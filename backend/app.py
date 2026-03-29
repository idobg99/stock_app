from flask_restful import Api
from flask import Flask
from flask_jwt_extended import JWTManager
from backend.database import db
from backend.routes import stock as StockAPI, user as UserAPI, predictions as PredicitonsAPI
from backend.config import Config
from backend.models.user_predictions import UserPrediction
import os
#from models import StockRecord
#from datetime import datetime, UTC, timedelta
from backend.utils.helper import Utils 
from flask_cors import CORS

#### TODO:
# implement a clean up service that will check if DB is close to capacity and clean the oldest stocks in there
# in insertion check DB storage and activate clean up accordingl
# add protfolio for users - their favorite stocks to show on their homepage and their prediction for this stock
# add to aggregated or regular history a label 


app = Flask(__name__, instance_relative_config=True)



CORS(
    app,
    resources={r"/*": {"origins": "http://localhost:5173"}},
    supports_credentials=False,   # set True only if you use cookies/auth
)



# app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"

PROJECT_INSTANCE_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "instance")
DB_PATH = os.path.join(PROJECT_INSTANCE_FOLDER, "database.db")
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DB_PATH}" 
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JWT_SECRET_KEY"] = "thebestkeyever" 

api = Api(app)
jwt = JWTManager(app)

# Initialize the database
db.init_app(app)  

# Stock API
api.add_resource(StockAPI.StockHistoryAPI, "/stock/<string:symbol>/history")
api.add_resource(StockAPI.StockHistoryDatesAPI, "/stock/<string:symbol>/historydates")
api.add_resource(StockAPI.StockQueryAPI, "/stock/<string:symbol>")

# Prediction API
api.add_resource(PredicitonsAPI.PredictionAPI, "/predictions")
api.add_resource(PredicitonsAPI.AllPredictionsAPI, "/predictions/all/<string:symbol>")

# User API
api.add_resource(UserAPI.UserQueryAPI, "/register/<string:user>")
api.add_resource(UserAPI.LoginAPI, "/login")

# Score API
api.add_resource(UserAPI.ScoresAPI, "/scores/<string:username>")
api.add_resource(UserAPI.TopScoresAPI, "/topscores")

# Users favorites API
api.add_resource(UserAPI.UserFavoriteStocksAPI, "/favorites/<string:username>")

@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
    return response

if __name__ == "__main__":  
    app.run(debug=Config.DEBUG)

###
# Start services - user_rating (runs every week)...



#with app.app_context():
 #   print("Database path:", DB_PATH)

#    rating = UserPrediction.rate_user("hadar")
#    print(rating)

# #    u = Users.add_user("ido", "123")

#  #   print(Utils.get_user_id("ido"))
    #db.drop_all()
    #db.create_all()
#     print("Database path:", os.path.abspath("database.db"))
#    stock = Stock.add_stock("AIG")  # Add stock
#    print(stock.id)  # Should print the stock object

    #d = StockRecord.get_record("AOS",days=150)
#    d =  StockRecord.get_record_range("AAPL")

    #res = StockRecord.clean_up() #add symbol of needed
    #print ("result: {} , error: {}".format(res["message"], res["error"]))

  #  print(len(d.items()))
    
    #for k,v in d.items():
     #   print("KEY: {} , VAL:{}".format(k,v))

  #  plot_stock_highs(d)

    #StockRecord.get_record_range("AAPL")

    #print(StockRecord.get_stock_price_at_date("AAPL", datetime.now(UTC) - timedelta(days=1)))










