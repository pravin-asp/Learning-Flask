from flask import Flask, jsonify
from flask_smorest import Api
from flask_jwt_extended import JWTManager
import os
#import secrets

from db import db
#from blocklist import BLOCKLIST
import models

from resources.items import blp as ItemBlueprint
from resources.stores import blp as StoreBlueprint
from resources.users import blp as UserBlueprint

def create_app(db_url = None):
    app = Flask(__name__)

    app.config["PROPAGATE_EXCEPTIONS"] = True
    app.config["API_TITLE"] = "Stores REST API"
    app.config["API_VERSION"] = "v1"
    app.config["OPENAPI_VERSION"] = "3.0.3"
    app.config["OPENAPI_URL_PREFIX"] = "/"
    app.config["OPENAPI_SWAGGER_UI_PATH"] = "/swagger-ui"
    app.config["OPENAPI_SWAGGER_UI_URL"] = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"
    app.config["SQLALCHEMY_DATABASE_URI"] = db_url or os.getenv("DATABASE_URL", "sqlite:///data.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JWT_SECRET_KEY"] = "pravin" #str(secrets.SystemRandom().getrandbits(128))
    db.init_app(app)
        
    api = Api(app)
    jwt = JWTManager(app)

    @jwt.token_in_blocklist_loader
    def check_if_token_in_blocklist(jwt_header, jwt_payload):
        return models.BlocklistModel.query.filter(models.BlocklistModel.blocklist_jwt == jwt_payload["jti"]).first()
        #return jwt_payload["jti"] in BLOCKLIST
    
    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return (
            jsonify(
                {"message" : "The token has been revoked", "error" : "token_revoked"}
            ),
            401,
        )
    
    @jwt.needs_fresh_token_loader
    def token_not_fresh_callback(jwt_header, jwt_payload):
        return (
            jsonify(
                {"message" : "The token needs a fresh token.", "error" : "fresh_token_needed"}
            ),
            401,
        )

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return (
            jsonify(
                {"message" : "The token has expired", "error" : "token_expired"}
            ),
            401,
        )
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return (
            jsonify(
                {"message" : "Signature verification failed.", "error" : "invalid_token"}
            ),
            401,
        )
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return (
            jsonify(
                {
                    "description" : "Request does not contain an access token.",
                    "error" : "authorization_required",
                }
            ),
            401,
        )

    with app.app_context():
        db.create_all()

    api.register_blueprint(ItemBlueprint)
    api.register_blueprint(StoreBlueprint)
    api.register_blueprint(UserBlueprint)

    return app

"""
@app.get("/store")
def get_store():
    return {"store" : list(stores.values())}

@app.post("/store")
def create_store():
    store_data = request.get_json()
    store_id = uuid.uuid4().hex
    store = {**store_data, "id" : store_id}
    stores[store_id] = store
    return store, 201

@app.get("/store/<string:store_id>")
def get_store_data(store_id):
    try:
        return stores[store_id]
    except KeyError:
        abort(400, message = "Store not found")

@app.delete("/store/<string:store_id>")
def delete_store(store_id):
    try:
        del stores[store_id]
        return {"message" : f"Store {store_id} deleted successfully"}
    except KeyError:
        abort(400, message = "Store id not found")

@app.get("/item")
def get_items():
    return {"item" : list(items.values())}

@app.post("/item")
def create_item():
    item_data = request.get_json()
    
    if item_data["store_id"] not in stores:
        abort(400, message = "Store id not found")
    
    item_id = uuid.uuid4().hex
    items[item_id] = {**item_data, "id" : item_id}
    return items[item_id], 201

@app.get("/item/<string:item_id>")
def get_item_data(item_id):
    try:
        return items[item_id]
    except KeyError:
        abort(400, message = "Item id not found.")

@app.put("/item/<string:item_id>")
def update_item(item_id):
    item_data = request.get_json()
    if "item_name" not in item_data or "item_price" not in item_data:
        abort(400, message = "Item name and Item price are mandatory for updation")
    
    try:
        updt_item = items[item_id]
        updt_item |= item_data
        return items[item_id]
    except KeyError:
        abort(400, message = "Item id not found.")

@app.delete("/item/<string:item_id>")
def delete_item(item_id):
    try:
        del items[item_id]
        return {"message" : f"Item {item_id} deleted successfully"}
    except KeyError:
        abort(400, message = "Item id not found")
"""