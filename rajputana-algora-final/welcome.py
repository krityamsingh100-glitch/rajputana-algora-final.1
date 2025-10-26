import logging
from datetime import datetime, timedelta
from typing import Dict, Optional
from pyrogram import Client
from pyrogram.types import Message, ChatPermissions
from pyrogram.errors import FloodWait, UserNotParticipant
from database import Database
from config import Config

logger = logging.getLogger(__name__)

class WelcomeSystem:
    def __init__(self, client: Client, db: Database):
        self.client = client
        self.db = db
    
    def format_welcome_message(self, template: str, user, chat) -> str:
        """Format welcome message with variables"""
        try:
            return template.format(
                mention=user.mention,
                first_name=user.first_name,
                last_name=user.last_name or "",
                username=user.username or "No username",
                id=user.id,
                chat_title=chat.title,
                chat_id=chat.id,
                count=chat.members_count
            )
        except Exception as e:
            logger.error(f"Error formatting welcome message: {e}")
            return f"Welcome {user.mention} to {chat.title}!"
    
    async def handle_new_members(self, message: Message) -> bool:
        """Handle new members joining the group"""
        try:
            chat_id = message.chat.id
            
            # Get group settings
            group_settings = await self.db.get_group(chat_id)
            if not group_settings:
                group_settings = {}
            
            # Check if welcome is enabled
            if not group_settings.get('welcome_enabled', True):
                return True
            
            for new_member in message.new_chat_members:
                user_id = new_member.id
                
                # Skip bots
                if new_member.is_bot:
                    continue
                
                # Get welcome message template
                welcome_template = group_settings.get(
                    'welcome_message', 
                    "🎉 Welcome {mention} to {chat_title}!"
                )
                
                # Format message
                welcome_text = self.format_welcome_message(
                    welcome_template, 
                    new_member, 
                    message.chat
                )
                
                # Send welcome message
                try:
                    welcome_msg = await self.client.send_message(
                        chat_id, 
                        welcome_text,
                        parse_mode="markdown"
                    )
                    
                    # Schedule deletion if auto-delete is enabled
                    delete_after = group_settings.get('delete_welcome_after', 0)
                    if delete_after > 0:
                        asyncio.create_task(
                            self.schedule_message_deletion(
                                chat_id, 
                                welcome_msg.id, 
                                delete_after
                            )
                        )
                
                except Exception as e:
                    logger.error(f"Error sending welcome message: {e}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error handling new members: {e}")
            return False
    
    async def handle_member_leave(self, message: Message) -> bool:
        """Handle members leaving the group"""
        try:
            chat_id = message.chat.id
            left_member = message.left_chat_member
            
            # Get group settings
            group_settings = await self.db.get_group(chat_id)
            if not group_settings:
                group_settings = {}
            
            # Check if goodbye is enabled
            if not group_settings.get('goodbye_enabled', False):
                return True
            
            # Skip bots
            if left_member.is_bot:
                return True
            
            # Get goodbye message template
            goodbye_template = group_settings.get(
                'goodbye_message',
                "👋 {mention} has left {chat_title}"
            )
            
            # Format message
            goodbye_text = self.format_welcome_message(
                goodbye_template,
                left_member,
                message.chat
            )
            
            # Send goodbye message
            try:
                goodbye_msg = await self.client.send_message(
                    chat_id,
                    goodbye_text,
                    parse_mode="markdown"
                )
                
                # Schedule deletion if auto-delete is enabled
                delete_after = group_settings.get('delete_goodbye_after', 0)
                if delete_after > 0:
                    asyncio.create_task(
                        self.schedule_message_deletion(
                            chat_id,
                            goodbye_msg.id,
                            delete_after
                        )
                    )
            
            except Exception as e:
                logger.error(f"Error sending goodbye message: {e}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error handling member leave: {e}")
            return False
    
    async def schedule_message_deletion(self, chat_id: int, message_id: int, delay: int):
        """Schedule message for deletion after delay"""
        try:
            await asyncio.sleep(delay)
            await self.client.delete_messages(chat_id, [message_id])
        except Exception as e:
            logger.error(f"Error deleting scheduled message: {e}")
    
    async def set_welcome_message(self, chat_id: int, message: str) -> bool:
        """Set custom welcome message"""
        try:
            return await self.db.update_group(chat_id, {
                'welcome_message': message
            })
        except Exception as e:
            logger.error(f"Error setting welcome message: {e}")
            return False
    
    async def set_goodbye_message(self, chat_id: int, message: str) -> bool:
        """Set custom goodbye message"""
        try:
            return await self.db.update_group(chat_id, {
                'goodbye_message': message
            })
        except Exception as e:
            logger.error(f"Error setting goodbye message: {e}")
            return False
    
    async def toggle_welcome(self, chat_id: int, enabled: bool) -> bool:
        """Toggle welcome messages"""
        try:
            return await self.db.update_group(chat_id, {
                'welcome_enabled': enabled
            })
        except Exception as e:
            logger.error(f"Error toggling welcome: {e}")
            return False
    
    async def toggle_goodbye(self, chat_id: int, enabled: bool) -> bool:
        """Toggle goodbye messages"""
        try:
            return await self.db.update_group(chat_id, {
                'goodbye_enabled': enabled
            })
        except Exception as e:
            logger.error(f"Error toggling goodbye: {e}")
            return False
    
    async def set_welcome_delete_time(self, chat_id: int, seconds: int) -> bool:
        """Set auto-delete time for welcome messages"""
        try:
            return await self.db.update_group(chat_id, {
                'delete_welcome_after': seconds
            })
        except Exception as e:
            logger.error(f"Error setting welcome delete time: {e}")
            return False
    
    async def set_goodbye_delete_time(self, chat_id: int, seconds: int) -> bool:
        """Set auto-delete time for goodbye messages"""
        try:
            return await self.db.update_group(chat_id, {
                'delete_goodbye_after': seconds
            })
        except Exception as e:
            logger.error(f"Error setting goodbye delete time: {e}")
            return False
    
    def get_welcome_variables(self) -> str:
        """Get available welcome message variables"""
        return """
**Welcome Message Variables:**

• `{mention}` - User mention
• `{first_name}` - User's first name
• `{last_name}` - User's last name
• `{username}` - User's username
• `{id}` - User's ID
• `{chat_title}` - Group name
• `{chat_id}` - Group ID
• `{count}` - Member count

**Example:**
`/setwelcome Welcome {mention} to {chat_title}! You are member #{count}.`
        """