from marshmallow import fields, Schema

class PlainItemSchema(Schema):
    item_id = fields.Str(dump_only = True)
    item_name = fields.Str(required = True)
    item_price = fields.Float(required = True)

class PlainStoreSchema(Schema):
    store_id = fields.Str(dump_only = True)
    store_name = fields.Str(required = True)
 
class ItemUpdateSchema(Schema):
    item_name = fields.Str()
    item_price = fields.Float()
    store_id = fields.Int()

class ItemSchema(PlainItemSchema):
    store_id = fields.Int(required = True, load_only = True) #load_only = True
    store = fields.Nested(PlainStoreSchema(), dump_only = True)

class StoreSchema(PlainStoreSchema):
    items = fields.List(fields.Nested(PlainItemSchema()), dump_only = True)

class UserSchema(Schema):
    user_id = fields.Int(dump_only = True)
    user_name = fields.Str(required = True)
    password = fields.Str(required = True, load_only = True)