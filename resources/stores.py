#import uuid
from flask import request
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

#from db import stores
from schemas import StoreSchema
from db import db
from models import StoreModel

blp = Blueprint("Stores", __name__, description = "Operations on stores")

@blp.route("/store/<string:store_id>")
class Store(MethodView):
    @blp.response(200, StoreSchema)
    def get(self, store_id):
        store = StoreModel.query.get_or_404(store_id)
        return store

        '''try:
            return stores[store_id]
        except KeyError:
            abort(400, message = "Store not found")'''

    def delete(self, store_id):
        store = StoreModel.query.get_or_404(store_id)        
        db.session.delete(store)
        db.session.commit()
        return {"message" : f"Store with id {store} has been deleted successfully."}
        #raise NotImplementedError("Deleting the store is not yet implemented.")
        '''try:
            del stores[store_id]
            return {"message" : f"Store {store_id} deleted successfully"}
        except KeyError:
            abort(400, message = "Store id not found")'''

@blp.route("/store")
class StoreList(MethodView):
    @blp.response(200, StoreSchema(many = True))
    def get(self):
        return StoreModel.query.all()
        #return stores.values()

    @blp.arguments(StoreSchema)
    @blp.response(201, StoreSchema)
    def post(self, store_data):
        store = StoreModel(**store_data)
        try:
            db.session.add(store)
            db.session.commit()
        except IntegrityError:
            abort(400, message = "The store name already exists. Try with different store name.")
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message = "An error occured while inserting the data in db.")
        return store
    
        '''store_data = request.get_json()
        store_id = uuid.uuid4().hex
        store = {**store_data, "store_id" : store_id}
        stores[store_id] = store
        return store'''

@blp.route("/store/data")
class Store(MethodView):
    @blp.response(200, StoreSchema)
    def get(self):
        store_id = request.args.get("store_id")
        store = StoreModel.query.get_or_404(store_id)
        return store