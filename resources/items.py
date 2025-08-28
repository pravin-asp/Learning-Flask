#import uuid
from flask import request
from flask.views import MethodView
from flask_smorest import Blueprint, abort
#from db import items, stores
from schemas import ItemSchema, ItemUpdateSchema
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from db import db
from models import ItemModel

blp = Blueprint("Items", __name__, description = "Operations on Items")

@blp.route("/item/<int:item_id>")
class Item(MethodView):
    @blp.response(200, ItemSchema)
    def get(self, item_id):
        item = ItemModel.query.get_or_404(item_id)
        return item

        '''try:
            return items[item_id]
        except KeyError:
            abort(400, message = "Item id not found.")'''

    '''@blp.arguments(ItemSchema) 
    @blp.response(200, ItemSchema)
    def patch(self, item_data, item_id):
        item = ItemModel.query.get(item_id) # get will return the data get_or_404 will return 404 error if data not present
        if item:
            item["item_name"] = item_data["item_name"]
            item["item_price"] = item_data["item_price"]
        else:
            item = ItemModel(id = item_id, **item_data)

        return item'''

    @blp.arguments(ItemUpdateSchema)
    @blp.response(201, ItemUpdateSchema)
    def put(self, item_data, item_id):
        item = ItemModel.query.get(item_id) # get will return the data get_or_404 will return 404 error if data not present
        if item:
            item["item_name"] = item_data["item_name"]
            item["item_price"] = item_data["item_price"]
        else:
            item = ItemModel(id = item_id, **item_data)

        return item

        '''# item_data = request.get_json()
        # if "item_name" not in item_data or "item_price" not in item_data:
        #     abort(400, message = "Item name and Item price are mandatory for updation")
        
        try:
            updt_item = items[item_id]
            updt_item |= item_data
            return items[item_id]
        except KeyError:
            abort(400, message = "Item id not found.")'''

    def delete(self, item_id):
        item = ItemModel.query.get_or_404(item_id)
        db.session.delete(item)
        db.session.commit()
        return {"message" : f"Item with id {item_id} has been deleted successfully."}
        #raise NotImplementedError("Deleting an item is not yet implemented.")

        '''try:
            del items[item_id]
            return {"message" : f"Item {item_id} deleted successfully"}
        except KeyError:
            abort(400, message = "Item id not found")'''

@blp.route("/item")
class ItemsList(MethodView):
    @blp.response(200, ItemSchema(many = True))
    def get(self):
        return ItemModel.query.all()
        #return items.values()

    @blp.arguments(ItemSchema)
    @blp.response(201, ItemSchema)
    def post(self, item_data):
        item = ItemModel(**item_data)

        try:
            db.session.add(item)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            abort(400, message = "The item name already exists. Try with different store name.")
        except SQLAlchemyError:
            db.session.rollback()
            abort(500, message = "An error occured while insering the data in db.")

        return item
    
        '''item_data = request.get_json()
        
        if item_data["store_id"] not in stores:
            abort(400, message = "Store id not found")
        
        item_id = uuid.uuid4().hex
        items[item_id] = {**item_data, "item_id" : item_id}
        return items[item_id], 201'''