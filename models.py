from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Order(db.Model):
    __tablename__ = "orders"
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    items = db.Column(db.Text, nullable=False)
    subtotal = db.Column(db.Float, nullable=False)
    tax = db.Column(db.Float, nullable=False)
    service_charge = db.Column(db.Float, nullable=False)
    grand_total = db.Column(db.Float, nullable=False)
    order_datetime = db.Column(db.DateTime, default=datetime.utcnow)
