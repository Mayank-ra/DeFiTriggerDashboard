import os
from typing import List, Dict, Optional
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import TelegramError

class TelegramNotificationService:
    def __init__(self, db_session_factory):
        self.session_factory = db_session_factory
        self.bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.bot = Bot(token=self.bot_token) if self.bot_token else None
        
    def is_enabled(self) -> bool:
        """Check if Telegram notifications are configured"""
        return self.bot is not None
    
    async def send_trigger_notification(self, trigger_info: Dict):
        """Send notification about a new trigger to all registered users"""
        if not self.is_enabled():
            print("[Telegram] Bot token not configured - skipping notifications")
            return
        
        from main import UserDB
        
        db = self.session_factory()
        try:
            users = db.query(UserDB).all()
            
            if not users:
                print("[Telegram] No registered users to notify")
                return
            
            trigger_id = trigger_info.get('trigger_id')
            title = trigger_info.get('title')
            description = trigger_info.get('description')
            apy = trigger_info.get('apy', 0)
            symbol = trigger_info.get('symbol')
            project = trigger_info.get('project')
            chain = trigger_info.get('chain')
            
            message = f"🚨 *New High Yield Opportunity Detected!*\n\n"
            message += f"*{title}*\n\n"
            message += f"📊 APY: `{apy:.2f}%`\n"
            message += f"💎 Token: `{symbol}`\n"
            message += f"⚡ Protocol: `{project}`\n"
            message += f"🌐 Chain: `{chain}`\n\n"
            message += f"_{description}_\n\n"
            message += f"Vote now on the dashboard!"
            
            keyboard = [
                [
                    InlineKeyboardButton("✅ Farm", callback_data=f"vote_{trigger_id}_farm"),
                    InlineKeyboardButton("❌ Skip", callback_data=f"vote_{trigger_id}_ignore")
                ],
                [InlineKeyboardButton("🌐 View Dashboard", url="https://your-dashboard-url.com")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            for user in users:
                try:
                    await self.bot.send_message(
                        chat_id=user.telegram_chat_id,
                        text=message,
                        parse_mode='Markdown',
                        reply_markup=reply_markup
                    )
                    print(f"[Telegram] Sent notification to user {user.telegram_username or user.telegram_user_id}")
                except TelegramError as e:
                    print(f"[Telegram] Error sending to user {user.telegram_user_id}: {e}")
            
        except Exception as e:
            print(f"[Telegram] Error in notification service: {e}")
        finally:
            db.close()
    
    async def register_user(self, telegram_user_id: str, telegram_chat_id: str, telegram_username: Optional[str] = None):
        """Register a new Telegram user for notifications"""
        from main import UserDB
        
        db = self.session_factory()
        try:
            existing = db.query(UserDB).filter(
                UserDB.telegram_user_id == telegram_user_id
            ).first()
            
            if existing:
                print(f"[Telegram] User {telegram_user_id} already registered")
                return {"success": False, "message": "User already registered"}
            
            new_user = UserDB(
                telegram_user_id=telegram_user_id,
                telegram_chat_id=telegram_chat_id,
                telegram_username=telegram_username
            )
            
            db.add(new_user)
            db.commit()
            
            print(f"[Telegram] Registered new user: {telegram_username or telegram_user_id}")
            return {"success": True, "message": "User registered successfully"}
            
        except Exception as e:
            db.rollback()
            print(f"[Telegram] Error registering user: {e}")
            return {"success": False, "message": str(e)}
        finally:
            db.close()
