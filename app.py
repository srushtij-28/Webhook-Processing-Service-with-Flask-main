import json
import hmac
import hashlib

from flask import Flask, request, jsonify

from models import db, WebhookEvent

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = \
    "sqlite:///webhooks.db"

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()

WEBHOOK_SECRET = "my-secret-key"


@app.route("/webhook", methods=["POST"])
def webhook():

    payload = request.data

    signature = request.headers.get(
        "X-Signature",
        ""
    )

    expected = hmac.new(
        WEBHOOK_SECRET.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(
        signature,
        expected
    ):
        return jsonify({
            "message": "Invalid signature"
        }), 401

    data = request.get_json()

    event = WebhookEvent(
        event_type=data["event"],
        payload=json.dumps(data)
    )

    db.session.add(event)
    db.session.commit()

    return jsonify({
        "message": "Webhook processed"
    })


@app.route("/events")
def events():

    records = WebhookEvent.query.all()

    return jsonify([
        {
            "id": r.id,
            "event": r.event_type,
            "received_at":
            r.received_at.isoformat()
        }
        for r in records
    ])


@app.route("/health")
def health():

    return jsonify({
        "status": "healthy"
    })


if __name__ == "__main__":
    app.run(debug=True)
