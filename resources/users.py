from flask.views import MethodView
from flask_smorest import Blueprint, abort
from passlib.hash import pbkdf2_sha256
from flask_jwt_extended import create_access_token, create_refresh_token, get_jwt_identity, jwt_required, get_jwt

from db import db
#from blocklist import BLOCKLIST
from models import UserModel
from models import BlocklistModel
from schemas import UserSchema

blp = Blueprint("users", __name__, description = "Operations on users")

@blp.route("/register")
class UserRegister(MethodView):
    @blp.arguments(UserSchema)
    @blp.response(201, UserSchema)
    def post(self, user_data):
        if UserModel.query.filter(UserModel.user_name == user_data["user_name"]).first():
            abort(400, message = "A user with that username already exists.")

        user = UserModel(
            user_name = user_data["user_name"],
            password = pbkdf2_sha256.hash(user_data["password"])
        )

        db.session.add(user)
        db.session.commit()

        return user
    
@blp.route("/login")
class UserLogin(MethodView):
    @blp.arguments(UserSchema)
    def post(self, user_data):
        user = UserModel.query.filter(UserModel.user_name == user_data["user_name"]).first()
        if user and pbkdf2_sha256.verify(user_data["password"], user.password):
            access_token = create_access_token(identity = user.user_id, fresh = True)
            refresh_token = create_refresh_token(identity = user.user_id)
            return {"access_token" : access_token, "refresh_token" : refresh_token}
        
        abort(401, message = "Invalid credentials.")

@blp.route("/refresh")
class TokenRefresh(MethodView):
    @jwt_required(refresh = True)
    def post(self):
        current_user = get_jwt_identity()
        new_token = create_access_token(identity = current_user, fresh = False)
        return {"access_token" : new_token}

@blp.route("/logout")
class userLogout(MethodView):
    @jwt_required()
    def post(self):
        blocklist = BlocklistModel(blocklist_jwt = get_jwt()["jti"])
        db.session.add(blocklist)
        db.session.commit()
        return {"message" : "Successfully logged out."}
        '''jti = get_jwt()["jti"]
        BLOCKLIST.add(jti)
        return {"message" : "Successfully logged out."}'''
    
@blp.route("/user/<int:user_id>")
class UserGetPost(MethodView):
    @blp.response(200, UserSchema)
    def get(self, user_id):
        user = UserModel.query.get_or_404(user_id)
        return user

    @blp.response(201)
    def delete(self, user_id):
        user = UserModel.query.get_or_404(user_id)
        db.session.delete(user)
        db.session.commit()
        return {"message" : f"User Id {user_id} has been deleted successfully"}
    
@blp.route("/user")
class UserGetPost(MethodView):
    @jwt_required()
    @blp.response(200, UserSchema(many = True))
    def get(self):
        users = UserModel.query.all()
        return users