from datetime import datetime, UTC, timedelta
from flask_restful import Resource
from flask import request
from backend.utils.helper import Utils
from backend.models.users import Users
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, JWTManager
from backend.models.users_score import UsersScore
from backend.models.user_favorites import UserFavorites

# User API
class UserQueryAPI(Resource):
    """User API for adding and fetching"""

    def get(self, user):
        return Utils.get_user_id(user)

    def post(self, user): #add security
        
        data = request.get_json()

        if "password" not in  data:
            return {"error" : "no password given"}, 400
        passhash = data["password"]
        result = Users.add_user(user,passhash)
        return  result , 200

    def delete(self, user):
        if not user:
            return {"message" : "missing user, use /user/\"username\" "}, 400
        return Users.delete_user(user), 200

class LoginAPI(Resource):
    def options(self):
        return {}, 200

    def post(self):
        data = request.get_json()

        # Validate input
        if not "username" in data or not "password" in data:
            return {"error" : "missing username or password"}, 400


        # Check if user exist
        if not Utils.get_user_id(data["username"]):
            return {"error" : "no such user exit"}, 404

        # Check password
        password = Users.query.filter_by(name=data["username"]).first().passhash

        if not password == data["password"]:
            return {"error" : "password is incorrect"}, 401

        # Generate JWT token
        access_token = create_access_token(identity=data["username"], expires_delta=timedelta(hours=2))

        return {"message": "Login successful.", "access_token": access_token}, 200
    
class ScoresAPI(Resource):

    def get(self, username):
        """return the scores for a spescific user"""

        print("WE ARE HERE")

        user_id = Utils.get_user_id(username)
        if not user_id:
            return {"error": "no such user exist"}, 404
        result = UsersScore.get_user_score(user_id)
        if "error" in result:
            return result, 400
        return result["user_scores"], 200
    
class TopScoresAPI(Resource):

    def get(self):
        limit = request.args.get("limit", 10, type=int)
        if not isinstance(limit, int) or limit <= 0:
            return {"error": "limit must be a positive integer"}, 400
        
        result = UsersScore.get_top_scores(limit)
        if "error" in result:
            return result, 400
        return result, 200

# API for the user's favorite stocks
class UserFavoriteStocksAPI(Resource):
    #@jwt_required()
    def get(self, username):
        #token = get_jwt_identity() # need to check if token is for this username!!!
        user_id = Utils.get_user_id(username)
        favorites = UserFavorites.get_favorites(user_id)

        if "error" in favorites:
            return favorites, 400

        #return the symbols not the id
        return {"favorites": [
            (Utils.get_stock_symbol(stock_id), exit_price) for stock_id, exit_price in favorites
        ]}, 200

    #@jwt_required()
    def post(self, username):
        # need to check if token is for this username!!!
        user_id = Utils.get_user_id(username)
        data = request.get_json()
        stock_symbol = data.get("stock_symbol")
        exit_price = data.get("exit_price", None)

        print(f"ADDING FAVORITE {user_id} , {stock_symbol} , {exit_price}")

        if not stock_symbol:
            return {"error": "stock_symbol is required"}, 400

        result = UserFavorites.add_favorite(user_id, stock_symbol, exit_price)
        return result, 200

    #@jwt_required()
    def delete(self, username):
        # need to check if token is for this username!!!
        user_id = Utils.get_user_id(username)
        data = request.get_json()
        stock_symbol = data.get("stock_symbol")

        if not stock_symbol:
            return {"error": "stock_symbol is required"}, 400

        result = UserFavorites.remove_favorite(user_id, stock_symbol)
        return result, 200