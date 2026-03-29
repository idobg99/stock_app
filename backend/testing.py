from flask import Flask
from backend.database import db
from backend.models.user_predictions import UserPrediction
from backend.models.stock_record import StockRecord
from backend.models.users_score import UsersScore
from backend.models.user_favorites import UserFavorites
import os
from datetime import datetime, UTC, timedelta
from backend.models.users import Users
import matplotlib.pyplot as plt
import numpy as np


# Initialize Flask app
app = Flask(__name__)

# Force the correct database path
PROJECT_INSTANCE_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "instance")
DB_PATH = os.path.join(PROJECT_INSTANCE_FOLDER, "database.db")
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DB_PATH}" 
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)  # Initialize database connection

# Update the prediction date for testing
def test1():
    price = StockRecord.get_stock_price_at_date("AAPL", datetime.strptime("2023-03-16", "%Y-%m-%d").date())
    # print("Database path:", os.path.abspath(DB_PATH))  

    predictions = db.session.query(UserPrediction).filter(UserPrediction.user_id == 3).all()
    
    for pred in predictions:
        print("there is one")
        print(f"User ID: {pred.user_id}, Predicted Price: {pred.predicted_price}, Date: {pred.date_predict}")
        pred.date_inserted = datetime.strptime("2023-03-16", "%Y-%m-%d").date()
        pred.original_price = price
    
    db.session.commit()
    print("SUCCESSFULLY CHANGED RECORDS.")

    # print(StockRecord.get_stock_price_at_date("AAPL", datetime.strptime("2024-03-16", "%Y-%m-%d").date()))

# Plot the predicitons of the users against the real stock price for testing
def test2():
    users = db.session.query(Users).all()
    for user in users:
        print(f"STARTED PLOTTING for {user.name}")
        # Plot the predicitons for this user
        predictions = UserPrediction.query.filter(UserPrediction.user_id==user.id).all()

        X = np.array([])
        Y = np.array([])

        for pred in predictions:
            print("GOT HERE")
            X = np.append(X, pred.date_predict)
            Y = np.append(Y, pred.predicted_price)

            print(f"X: {pred.date_predict} , Y: {pred.predicted_price}")

        plt.plot(X, Y, marker="o")
        plt.title(user.name)
        plt.legend()
        plt.grid(True)
        plt.xticks(rotation=45)

        plt.show(block=False)


    final = input("press ENTER to stop")

def test3():
    # try:
    #     score = UsersScore(user_id=6,score=1,timestamp=datetime.now(UTC).date())
    #     db.session.add(score)
    #     db.session.commit()
    #     print("did it")
    # except Exception as e:
    #     print("failed")
    #     print(e)    

    result = UsersScore.get_top_scores(3)
    #print(result)

    if("top_scores" in result):
        for entry in result["top_scores"]:
            print(entry)

with app.app_context():
    from datetime import date

    # Delete all UserPrediction entries older than 2024
    # cutoff_date = date(2024, 1, 1)
    # db.session.query(UserPrediction).filter(UserPrediction.date_predict < cutoff_date).delete(synchronize_session=False)
    # db.session.commit()

    #UserPrediction.rate_user(username="ido", all_predictions=False)

    # # Dates
    # yesterday = date.today() - timedelta(days=1)
    # two_weeks_ago = date.today() - timedelta(days=14)

    # # Add predictions for user ido (user_id=1)
    # pred1 = UserPrediction(
    #     user_id=1,
    #     stock_id=1,  # AAPL
    #     predicted_price=150,
    #     date_predict=yesterday,
    #     original_price=148,
    #     date_inserted=yesterday,
    #     rate_accuracy=-1
    # )
    # pred2 = UserPrediction(
    #     user_id=1,
    #     stock_id=2,  # NVDA
    #     predicted_price=600,
    #     date_predict=yesterday,
    #     original_price=590,
    #     date_inserted=yesterday,
    #     rate_accuracy=-1
    # )
    # pred3 = UserPrediction(
    #     user_id=1,
    #     stock_id=1,  # AAPL
    #     predicted_price=140,
    #     date_predict=two_weeks_ago,
    #     original_price=138,
    #     date_inserted=two_weeks_ago,
    #     rate_accuracy=-1
    # )

    # db.session.add(pred1)
    # db.session.add(pred2)
    # db.session.add(pred3)
    # db.session.commit()

    UserFavorites.__table__.drop(db.engine)
    db.session.commit()
    UserFavorites.__table__.create(db.engine)
    db.session.commit()

    fav1 = UserFavorites.add_favorite(2, 3, -1)
    fav2 = UserFavorites.add_favorite(2, 4, -1)

    print(fav1) ############# FIX!!!!
    print(fav2)

    db.create_all()

    # db.session.query(UserPrediction).delete()
    # db.session.query(UsersScore).delete()
    # db.session.commit()


    # pred1 = UserPrediction(id=1, user_id=1, stock_id=1, predicted_price=156, date_predict=datetime.strptime("2023-03-17", "%Y-%m-%d").date(), original_price=100, date_inserted=datetime.strptime("2023-03-16", "%Y-%m-%d").date(), rate_accuracy=-1)
    # pred2 = UserPrediction(id=2, user_id=2, stock_id=2, predicted_price=150, date_predict=datetime.strptime("2023-03-17", "%Y-%m-%d").date(), original_price=145, date_inserted=datetime.strptime("2023-03-16", "%Y-%m-%d").date(), rate_accuracy=-1)
    # pred3 = UserPrediction(id=3, user_id=1, stock_id=3, predicted_price=130, date_predict=datetime.strptime("2023-03-17", "%Y-%m-%d").date(), original_price=100, date_inserted=datetime.strptime("2023-03-16", "%Y-%m-%d").date(), rate_accuracy=-1)
    # pred4 = UserPrediction(id=4, user_id=2, stock_id=1, predicted_price=140, date_predict=datetime.strptime("2023-03-17", "%Y-%m-%d").date(), original_price=100, date_inserted=datetime.strptime("2023-03-16", "%Y-%m-%d").date(), rate_accuracy=-1)
    # pred5 = UserPrediction(id=5, user_id=1, stock_id=2, predicted_price=100, date_predict=datetime.strptime("2023-03-17", "%Y-%m-%d").date(), original_price=100, date_inserted=datetime.strptime("2023-03-16", "%Y-%m-%d").date(), rate_accuracy=-1)
    # pred6 = UserPrediction(id=6, user_id=2, stock_id=3, predicted_price=10, date_predict=datetime.strptime("2023-03-17", "%Y-%m-%d").date(), original_price=100, date_inserted=datetime.strptime("2023-03-16", "%Y-%m-%d").date(), rate_accuracy=-1)
    # pred7 = UserPrediction(id=7, user_id=1, stock_id=1, predicted_price=6, date_predict=datetime.strptime("2023-03-17", "%Y-%m-%d").date(), original_price=100, date_inserted=datetime.strptime("2023-03-16", "%Y-%m-%d").date(), rate_accuracy=-1)


    # db.session.add(pred1)
    # db.session.add(pred2)
    # db.session.add(pred3)
    # db.session.add(pred4)
    # db.session.add(pred5)
    # db.session.add(pred6)
    # db.session.add(pred7)

    # db.session.commit()

    #UserPrediction.rate_users(all_predictions=True)

    # UserPrediction.rate_user("ido", all_predictions=True)
    # UserPrediction.rate_user("hadar", all_predictions=True) #######


    #test3()
    # print("testing...")
    # option  = input("enter the test option: ")

    # if option == "1":
    #     test1()
    # elif option == "2":
    #     test2()

    #test2()





