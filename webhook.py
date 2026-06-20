import os
import requests
from fastapi import APIRouter, Request, Depends, HTTPException, Header, Query, BackgroundTasks
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from database import SessionLocal
from models import User, Message
from ai_service import AIService
from auth import verify_webhook_signature

router = APIRouter(prefix="/webhook", tags=["Webhook"])
ai_service = AIService()

META_VERIFY_TOKEN = os.getenv("META_VERIFY_TOKEN", "")
META_ACCESS_TOKEN = os.getenv("META_ACCESS_TOKEN", "")
INSTAGRAM_BUSINESS_ACCOUNT_ID = os.getenv("INSTAGRAM_BUSINESS_ACCOUNT_ID", "")

def send_instagram_dm(recipient_id: str, text: str) -> bool:
    if not META_ACCESS_TOKEN:
        return False
    url = "https://graph.facebook.com/v19.0/me/messages"
    params = {"access_token": META_ACCESS_TOKEN}
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": text}
    }
    try:
        response = requests.post(url, json=payload, params=params, timeout=10)
        return response.status_code == 200
    except Exception:
        return False

def process_message_task(sender_id: str, text: str):
    db = SessionLocal()
    try:
        clean_text = text.strip().lower()

        user = db.query(User).filter(User.id == sender_id).first()
        if not user:
            user = User(id=sender_id, reply_enabled=True)
            db.add(user)
            db.commit()
            db.refresh(user)

        if clean_text == "#off":
            user.reply_enabled = False
            db.commit()
            reply_text = "تم إيقاف الرد التلقائي. الإدارة ستتواصل معك مباشرة."
            db.add(Message(user_id=sender_id, sender_type="bot", text=reply_text))
            db.commit()
            send_instagram_dm(sender_id, reply_text)
            return

        elif clean_text == "#on":
            user.reply_enabled = True
            db.commit()
            reply_text = "تم تفعيل الرد التلقائي مجدداً. تفضل، كيف أكدر أساعدك؟"
            db.add(Message(user_id=sender_id, sender_type="bot", text=reply_text))
            db.commit()
            send_instagram_dm(sender_id, reply_text)
            return

        db.add(Message(user_id=sender_id, sender_type="user", text=text))
        db.commit()

        if not user.reply_enabled:
            return

        history = db.query(Message).filter(Message.user_id == sender_id).order_by(Message.created_at.asc()).all()

        bot_reply = ai_service.generate_reply(history[:-1], text)

        db.add(Message(user_id=sender_id, sender_type="bot", text=bot_reply))
        db.commit()

        send_instagram_dm(sender_id, bot_reply)
    finally:
        db.close()

@router.get("")
def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
    hub_verify_token: str = Query(None, alias="hub.verify_token")
):
    if hub_mode == "subscribe" and hub_verify_token == META_VERIFY_TOKEN:
        return PlainTextResponse(str(hub_challenge))
    raise HTTPException(status_code=403, detail="Verification token mismatch")

@router.post("")
async def receive_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_hub_signature: str = Header(None, alias="X-Hub-Signature")
):
    body_bytes = await request.body()

    if x_hub_signature and not verify_webhook_signature(body_bytes, x_hub_signature):
        raise HTTPException(status_code=403, detail="Invalid request signature")

    payload = await request.json()

    if payload.get("object") == "instagram":
        for entry in payload.get("entry", []):
            for event in entry.get("messaging", []):
                sender_id = event.get("sender", {}).get("id")
                recipient_id = event.get("recipient", {}).get("id")

                if sender_id and sender_id != INSTAGRAM_BUSINESS_ACCOUNT_ID:
                    message_info = event.get("message", {})
                    message_text = message_info.get("text")
                    is_echo = message_info.get("is_echo", False)

                    if message_text and not is_echo:
                        background_tasks.add_task(process_message_task, sender_id, message_text)

    return {"status": "success"}