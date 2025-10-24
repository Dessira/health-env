from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app import db
from app.models import Tag, User
from app.schemas import tag_schema

tags_bp = Blueprint('tags', __name__)

@tags_bp.route('/tags', methods=['GET'])
def get_tags():
    tags = Tag.query.all()
    return jsonify({
        "tags": [{"id": tag.id, "name": tag.name} for tag in tags]
    }), 200

@tags_bp.route('/tags', methods=['POST'])
@jwt_required()
def create_tag():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or not user.is_creator:
        return jsonify({"error": "Only creators can add tags"}), 403
    
    try:
        data = tag_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": err.messages}), 400
    
    if Tag.query.filter_by(name=data['name']).first():
        return jsonify({"error": "Tag already exists"}), 400
    
    new_tag = Tag(name=data['name'])
    db.session.add(new_tag)
    db.session.commit()
    
    return jsonify({
        "message": "Tag created successfully",
        "tag": {"id": new_tag.id, "name": new_tag.name}
    }), 201