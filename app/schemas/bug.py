from .user import UserSchema

from flask_marshmallow import Schema
from marshmallow import fields, validate


class BugSchema(Schema):
    # Marshmallow handles the date formatting (isoformat) automatically.
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True, validate=validate.Length(min=1))
    description = fields.Str()
    status = fields.Str()
    created_at = fields.DateTime(format='iso')
    updated_at = fields.DateTime(format='iso')
    user_id = fields.Int()

    reporter = fields.Nested(UserSchema, only=("username", "email"))

# Instantiate schemas for use in routes
bug_schema = BugSchema()  # For single object output (GET /<int:bug_id>)
bugs_schema = BugSchema(many=True) # For list output (GET /)
