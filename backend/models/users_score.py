from backend.database import db
from backend.models.users import Users
from backend.utils.helper import Utils

class UsersScore(db.Model):
    #id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'),primary_key=True, nullable=False)
    score = db.Column(db.Integer, nullable=False)
    timestamp = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)

    @staticmethod
    def get_top_scores(limit=10):
        try:
            top_scores = UsersScore.query.order_by(UsersScore.score.desc()).limit(limit).all()
            result = []
            for score_entry in top_scores:
                user = score_entry.user_id
                result.append({
                    "user_id": user,
                    "username": Utils.get_username(score_entry.user_id),
                    "score": score_entry.score,
                    "timestamp": score_entry.timestamp.strftime('%Y-%m-%d %H:%M:%S')
                })
            return {"top_scores": result}
        except Exception as e:
            return {"error": f"could not retrieve top scores because exception: {e}"}
        
    @staticmethod
    def get_user_score(user_id):
        try:
            user_scores = UsersScore.query.filter_by(user_id=user_id).order_by(UsersScore.timestamp.desc()).all()
            result = []
            for score_entry in user_scores:
                result.append({
                    "user_id": score_entry.user_id,
                    "username": Utils.get_username(score_entry.user_id),
                    "score": score_entry.score,
                    "timestamp": score_entry.timestamp.strftime('%Y-%m-%d %H:%M:%S')
                })
            return {"user_scores": result}
        except Exception as e:
            return {"error": f"could not retrieve user scores because exception: {e}"}
        
    @staticmethod
    def update_score(user_id, score, add=False):
        """update the score of the {username} to current_score + score"""
        try:
            # Get user entry
            user = UsersScore.query.filter_by(user_id=user_id).first()
            if not user:
                user = UsersScore(user_id=user_id, score=0)
                db.session.add(user)
            if not add:
                user.score = score
            else:
                user.score += score
            db.session.commit()

            return {"message" : f"Successfully updated the score for {Utils.get_username(user_id)} to {user.score}"}

        except Exception as e:
            return {"error" : f"error occured because {e}"}