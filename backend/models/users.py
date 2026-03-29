from backend.database import db
from backend.utils.helper import Utils

class Users(db.Model): 
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    passhash = db.Column(db.String(100),nullable=True)
    score = db.Column(db.Integer, nullable=False)

    @staticmethod
    def add_user(user, passhash):
        try:
            user_db = Users.query.filter_by(name=user).first()
            if not user_db:
                user_db = Users(name=user, passhash=passhash, score=0)
                db.session.add(user_db)
                db.session.commit()
            else:
                return {"message" : "user already exist."}
            return Users.query.filter_by(name=user).first().id
        
        except Exception as e:
            db.session.rollback()
            return {"error" : f"could not add user because exception: {e}"}

    @staticmethod
    def delete_user(user): 
        try:
            user_db = Users.query.filter_by(name=user).first()
            if not user_db:
                return {"message" : "user does not exist."}
            db.session.delete(user_db)
            db.session.commit()
            return {"message" : "user deleted successfuly"}
        except Exception as e:
            db.session.rollback()
            return {"error" : f"could not delete because exception: {e}"}
        
    # def update_score(username, score):
    #     """update the score of the {username} to current_score + score"""
    #     try:
    #         # Get user
    #         user_id = Utils.get_user_id(username)
    #         user = Users.query.filter_by(id=user_id).first()

    #         # Update the user score 
    #         #print(f"USER {username} SCORE: {user.score} and the new score should be: {user.score + score} and the actual score is: {score}")
    #         user.score = user.score + score
    #         db.session.commit()

    #         return {"message" : f"Successfully updated the score for {username} to {score}"}

    #     except Exception as e:
    #         return {"error" : f"error occured because {e}"}
    
