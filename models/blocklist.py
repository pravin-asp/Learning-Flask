from db import db

class BlocklistModel(db.Model):
    __tablename__ = "blocklist"

    blocklist_id = db.Column(db.Integer, primary_key = True)
    blocklist_jwt = db.Column(db.String(1000), unique = True, nullable = False)