"""
Firebase Admin SDK service for push notifications.
"""

import os
import json
from typing import Optional

# Lazy-initialize to avoid crash if credentials are missing
_firebase_app = None


def _get_firebase():
    global _firebase_app
    if _firebase_app:
        return _firebase_app
    try:
        import firebase_admin
        from firebase_admin import credentials, messaging

        cred_path = os.environ.get("FIREBASE_CREDENTIALS_PATH", "firebase-credentials.json")
        if os.path.exists(cred_path):
            cred = credentials.Certificate(cred_path)
            _firebase_app = firebase_admin.initialize_app(cred)
        else:
            print("[Firebase] Credentials file not found – notifications disabled")
    except Exception as e:
        print(f"[Firebase] Init failed: {e}")
    return _firebase_app


def send_push_notification(fcm_token: str, title: str, body: str, data: dict = None) -> bool:
    """Send FCM push notification to a device."""
    _get_firebase()
    try:
        from firebase_admin import messaging
        message = messaging.Message(
            notification=messaging.Notification(title=title, body=body),
            data={k: str(v) for k, v in (data or {}).items()},
            token=fcm_token,
        )
        messaging.send(message)
        return True
    except Exception as e:
        print(f"[Firebase] Send failed: {e}")
        return False


def send_notification_to_user(user, title: str, body: str, data: dict = None):
    """Send notification to a user's FCM token."""
    if user and user.fcm_token:
        send_push_notification(user.fcm_token, title, body, data)


def send_multicast(tokens: list, title: str, body: str, data: dict = None) -> int:
    """Send to multiple devices. Returns success count."""
    _get_firebase()
    try:
        from firebase_admin import messaging
        message = messaging.MulticastMessage(
            notification=messaging.Notification(title=title, body=body),
            data={k: str(v) for k, v in (data or {}).items()},
            tokens=tokens,
        )
        response = messaging.send_each_for_multicast(message)
        return response.success_count
    except Exception as e:
        print(f"[Firebase] Multicast failed: {e}")
        return 0
