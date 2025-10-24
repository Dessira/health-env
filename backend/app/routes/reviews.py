from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app import db
from app.models import Review, Event
from app.schemas import review_schema

reviews_bp = Blueprint('reviews', __name__)

@reviews_bp.route('/events/<int:event_id>/reviews', methods=['POST'])
@jwt_required()
def create_review(event_id):
    user_id = get_jwt_identity()
    event = Event.query.get_or_404(event_id)
    
    # Check if user has already reviewed this event
    existing_review = Review.query.filter_by(user_id=user_id, event_id=event_id).first()
    if existing_review:
        return jsonify({"error": "You have already reviewed this event"}), 400
    
    try:
        data = review_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": err.messages}), 400
    
    new_review = Review(
        content=data['content'],
        rating=data['rating'],
        user_id=user_id,
        event_id=event_id
    )
    
    db.session.add(new_review)
    db.session.commit()
    
    return jsonify({
        "message": "Review created successfully",
        "review": {
            "id": new_review.id,
            "content": new_review.content,
            "rating": new_review.rating,
            "created_at": new_review.created_at.isoformat(),
            "user": {
                "id": new_review.user.id,
                "username": new_review.user.username
            }
        }
    }), 201

@reviews_bp.route('/reviews/<int:review_id>', methods=['PUT'])
@jwt_required()
def update_review(review_id):
    user_id = get_jwt_identity()
    review = Review.query.get_or_404(review_id)
    
    if review.user_id != user_id:
        return jsonify({"error": "You can only update your own reviews"}), 403
    
    try:
        data = review_schema.load(request.json)
    except ValidationError as err:
        return jsonify({"error": err.messages}), 400
    
    review.content = data['content']
    review.rating = data['rating']
    
    db.session.commit()
    
    return jsonify({
        "message": "Review updated successfully",
        "review": {
            "id": review.id,
            "content": review.content,
            "rating": review.rating,
            "created_at": review.created_at.isoformat()
        }
    }), 200

@reviews_bp.route('/reviews/<int:review_id>', methods=['DELETE'])
@jwt_required()
def delete_review(review_id):
    user_id = get_jwt_identity()
    review = Review.query.get_or_404(review_id)
    
    if review.user_id != user_id:
        return jsonify({"error": "You can only delete your own reviews"}), 403
    
    db.session.delete(review)
    db.session.commit()
    
    return jsonify({"message": "Review deleted successfully"}), 200