from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app import db
from app.models import Reply, Review, Event
from app.schemas import reply_schema

replies_bp = Blueprint('replies', __name__)

@replies_bp.route('/reviews/<int:review_id>/replies', methods=['POST'])
@jwt_required()
def create_reply(review_id):
    user_id = get_jwt_identity()
    review = Review.query.get_or_404(review_id)
    event = Event.query.get(review.event_id)
    
    # Only the event creator or review author can reply to reviews
    if event.creator_id != user_id and review.user_id != user_id:
        return jsonify({"error": "Only the event creator or review author can reply to this review"}), 403
    
    try:
        data = reply_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": err.messages}), 400
    
    new_reply = Reply(
        content=data['content'],
        user_id=user_id,
        review_id=review_id
    )
    
    db.session.add(new_reply)
    db.session.commit()
    
    return jsonify({
        "message": "Reply created successfully",
        "reply": {
            "id": new_reply.id,
            "content": new_reply.content,
            "created_at": new_reply.created_at.isoformat(),
            "user": {
                "id": new_reply.user.id,
                "username": new_reply.user.username
            }
        }
    }), 201

@replies_bp.route('/replies/<int:reply_id>', methods=['PUT'])
@jwt_required()
def update_reply(reply_id):
    user_id = get_jwt_identity()
    reply = Reply.query.get_or_404(reply_id)
    
    if reply.user_id != user_id:
        return jsonify({"error": "You can only update your own replies"}), 403
    
    try:
        data = reply_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": err.messages}), 400
    
    reply.content = data['content']
    
    db.session.commit()
    
    return jsonify({
        "message": "Reply updated successfully",
        "reply": {
            "id": reply.id,
            "content": reply.content,
            "created_at": reply.created_at.isoformat()
        }
    }), 200

@replies_bp.route('/replies/<int:reply_id>', methods=['DELETE'])
@jwt_required()
def delete_reply(reply_id):
    user_id = get_jwt_identity()
    reply = Reply.query.get_or_404(reply_id)
    
    if reply.user_id != user_id:
        return jsonify({"error": "You can only delete your own replies"}), 403
    
    db.session.delete(reply)
    db.session.commit()
    
    return jsonify({"message": "Reply deleted successfully"}), 200