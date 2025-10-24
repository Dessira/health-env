from marshmallow import Schema, fields, validate

class UserSchema(Schema):
    username = fields.String(required=True, validate=validate.Length(min=3, max=50))
    email = fields.Email(required=True)
    password = fields.String(required=True, validate=validate.Length(min=6))
    is_creator = fields.Boolean()

class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True)

class TagSchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=2, max=50))

class EventSchema(Schema):
    title = fields.String(required=True, validate=validate.Length(min=5, max=100))
    description = fields.String(required=True, validate=validate.Length(min=10))
    location = fields.String(required=True)
    event_date = fields.DateTime(required=True)
    is_free = fields.Boolean()
    discount_percentage = fields.Float(validate=validate.Range(min=0, max=100))
    tags = fields.List(fields.Integer())

class ReviewSchema(Schema):
    content = fields.String(required=True, validate=validate.Length(min=5))
    rating = fields.Integer(required=True, validate=validate.Range(min=1, max=5))

class ReplySchema(Schema):
    content = fields.String(required=True, validate=validate.Length(min=1))