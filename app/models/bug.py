from .. import db
from .base import AuditMixin


STATUS_CHOICES = ['open', 'closed']

class Bug(db.Model, AuditMixin):
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default='open')
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    def __init__(self, **kwargs):
        # Validate status upon creation
        if kwargs.get('status') and kwargs['status'] not in STATUS_CHOICES:
            raise ValueError(f"Status must be one of {STATUS_CHOICES}")
        super().__init__(**kwargs)

    def set_status(self, new_status):
        if new_status not in STATUS_CHOICES:
            raise ValueError(f"Status must be one of {STATUS_CHOICES}")
        self.status = new_status
