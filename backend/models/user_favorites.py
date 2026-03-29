from backend.database import db
from backend.utils.helper import Utils
#from backend.models.users import Users

class UserFavorites(db.Model):
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), primary_key=True, nullable=False)
    #stock_symbol = db.Column(db.String(10), primary_key=True, nullable=False)
    stock_id = db.Column(db.Integer, primary_key=True, nullable=False)
    exit_price = db.Column(db.Float, nullable=True)

    @staticmethod
    def add_favorite(user_id, stock_symbol, exit_price=None):
        try:
            stock_id = Utils.get_stock_id(stock_symbol)
            favorite = UserFavorites.query.filter_by(user_id=user_id, stock_id=stock_id).first()
            if not favorite:
                favorite = UserFavorites(user_id=user_id, stock_id=stock_id, exit_price=exit_price)

                print(f"FAVORITE TO ADD: {favorite.user_id}, {favorite.stock_id}, {favorite.exit_price}")
                
                db.session.add(favorite)
                db.session.commit()
                return {"message": "Stock added to favorites."}
            else:
                return {"message": "Stock already in favorites."}
        except Exception as e:
            db.session.rollback()
            return {"error": f"could not add favorite because exception: {e}"}

    @staticmethod
    def remove_favorite(user_id, stock_id):
        try:
            favorite = UserFavorites.query.filter_by(user_id=user_id, stock_id=stock_id).first()
            if favorite:
                db.session.delete(favorite)
                db.session.commit()
                return {"message": "Stock removed from favorites."}
            else:
                return {"message": "Stock not found in favorites."}
        except Exception as e:
            db.session.rollback()
            return {"error": f"could not remove favorite because exception: {e}"}

    @staticmethod
    def get_favorites(user_id):
        try:
            favorites = UserFavorites.query.filter_by(user_id=user_id).all()
            return [(fav.stock_id, fav.exit_price) for fav in favorites]
        except Exception as e:
            return {"error": f"could not retrieve favorites because exception: {e}"}
        
    @staticmethod
    def get_favorites_many_users(user_id_list):
        try:
            favorites = UserFavorites.query.filter(UserFavorites.user_id.in_(user_id_list)).all()
            result = {}
            for fav in favorites:
                if fav.user_id not in result:
                    result[fav.user_id] = []
                result[fav.user_id].append((fav.stock_id, fav.exit_price))
            return result
        except Exception as e:
            return {"error": f"could not retrieve favorites because exception: {e}"}