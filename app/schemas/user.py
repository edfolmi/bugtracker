from marshmallow_sqlalchemy import SQLAlchemyAutoSchema
from app.models.user import User


class UserSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = User
        fields = ("id", "username", "email", "created_at", "updated_at")

# Create instances for single object or list output
user_schema = UserSchema()
users_schema = UserSchema(many=True)
