from ..extensions import db

from sqlalchemy.sql import func


class AuditMixin:
    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, 
                           server_default=func.now())
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, 
                           server_default=func.now(), 
                           onupdate=func.now())
