from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class WebhookEvent(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    event_type = db.Column(
        db.String(100),
        nullable=False
    )

    payload = db.Column(
        db.Text,
        nullable=False
    )

    received_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )
