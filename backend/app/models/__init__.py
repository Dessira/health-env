# Import models to make them available when importing from app.models
from app.models.user import User
from app.models.event import Event
from app.models.tag import Tag
from app.models.review import Review
from app.models.reply import Reply
from app.models.associations import event_tags, user_wishlists