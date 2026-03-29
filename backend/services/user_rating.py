from backend.models import users as Users

class Rating():

    @staticmethod
    def score_prediction(original_date, prediction_date, predicted_price, real_price):
        #prices should be closing prices

        pass
    
    @staticmethod
    def rank(username):
        # take all unscored predicitons for this user
        # rate each preduiciton by the scoring system
        # sum all the points
        # add to the user total score
        # return the score added
        pass

    @staticmethod
    def rankall():
        user_ids = Users.query.with_entities(Users.id).all()

        for user_id in user_ids:
            Rating.rank(user_id) 