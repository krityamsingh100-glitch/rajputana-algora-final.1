# bot.py - Main Bot File

```python
import os
import asyncio
from pyrogram import Client, filters, idle
from pyrogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
    ChatPermissions, ChatPrivileges
)
from config import *
from modules.moderation import *
from modules.music import MusicPlayer
from modules.antispam import AntiSpam
from modules.welcome import WelcomeSystem
from modules.federation import Federation
from modules.filters import FilterSystem
from modules.nsfw import NSFWDetector
from modules.admin import AdminTools
from modules.database import Database
from modules.helpers import *

# Initialize Bot
app = Client(
    "Algora",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

# Initialize Userbot for Music
userbot = Client(
    "AlgoraUserbot",
    api_id=API_ID,
    api_hash=API_HASH,
    session_string=None  # Will be generated on first run
)

# Initialize Modules
db = Database()
music_player = MusicPlayer(app, userbot)
antispam = AntiSpam(app, db)
welcome_system = WelcomeSystem(app, db)
federation = Federation(app, db)
filter_system = FilterSystem(app, db)
nsfw_detector = NSFWDetector(app, db)
admin_tools = AdminTools(app, db)

# Start Command with Intro Video
@app.on_message(filters.command("start"))
async def start_command(client: Client, message: Message):
    user_id = message.from_user.id
    
    # Send intro video
    intro_text = """
**Welcome to Algora Bot! 🎉**

Your All-in-One Telegram Group Management Solution

I'm equipped with:
✅ Advanced Moderation Tools
✅ Anti-Spam & NSFW Detection  
✅ High-Quality Music Player
✅ Federation System
✅ Custom Filters & More!

Click Help to explore all features.
    """
    
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📚 Help", callback_data="help_main"),
            InlineKeyboardButton("ℹ️ About", callback_data="about")
        ],
        [
            InlineKeyboardButton("👥 Support Group", url="https://t.me/spiciiiii"),
            InlineKeyboardButton("📢 Updates", url="https://t.me/Titanzx")
        ],
        [
            InlineKeyboardButton("➕ Add Me to Your Group", url=f"https://t.me/{BOT_USERNAME}?startgroup=true")
        ]
    ])
    
    await message.reply_video(
        video=START_VIDEO_URL,
        caption=intro_text,
        reply_markup=keyboard
    )

# Help System with Inline Buttons
@app.on_callback_query(filters.regex("help_"))
async def help_callback(client: Client, callback: CallbackQuery):
    data = callback.data.split("_")[1]
    
    help_sections = {
        "main": {
            "text": """
**📚 Algora Bot - Help Menu**

Select a category to learn more:
            """,
            "buttons": [
                [
                    InlineKeyboardButton("👮 Moderation", callback_data="help_moderation"),
                    InlineKeyboardButton("🛡️ Anti-Spam", callback_data="help_antispam")
                ],
                [
                    InlineKeyboardButton("🎵 Music", callback_data="help_music"),
                    InlineKeyboardButton("👋 Welcome", callback_data="help_welcome")
                ],
                [
                    InlineKeyboardButton("🔗 Federation", callback_data="help_federation"),
                    InlineKeyboardButton("🔍 Filters", callback_data="help_filters")
                ],
                [
                    InlineKeyboardButton("🔞 NSFW Detection", callback_data="help_nsfw"),
                    InlineKeyboardButton("⚙️ Admin Tools", callback_data="help_admin")
                ],
                [InlineKeyboardButton("🔙 Back", callback_data="start")]
            ]
        },
        "moderation": {
            "text": """
**👮 Moderation Commands**

**Ban Users:**
• `/ban` - Ban user permanently
• `/tban <time>` - Temporary ban (e.g., /tban 1d)
• `/dban` - Delete message + ban
• `/sban` - Silent ban (no notification)
• `/unban` - Unban user

**Mute Users:**
• `/mute` - Mute user permanently
• `/tmute <time>` - Temporary mute
• `/dmute` - Delete message + mute
• `/smute` - Silent mute
• `/unmute` - Unmute user

**Other Actions:**
• `/kick` - Kick user (can rejoin)
• `/dkick` - Delete message + kick
• `/skick` - Silent kick
• `/warn` - Warn user
• `/unwarn` - Remove warning

**Permissions:**
• `/restrict` - Restrict user permissions
• `/promote` - Promote to admin
• `/demote` - Demote from admin

Time formats: m (minutes), h (hours), d (days), w (weeks)
            """,
            "buttons": [[InlineKeyboardButton("🔙 Back", callback_data="help_main")]]
        },
        "antispam": {
            "text": """
**🛡️ Anti-Spam Features**

**CAPTCHA System:**
• Button-based verification
• Math problems
• Image challenges
• Custom timeout settings

**Spam Detection:**
• Duplicate message removal
• Flood control (rate limiting)
• Link/URL filtering
• Inline button detection
• CAS integration

**Commands:**
• `/antiraid on/off` - Toggle raid protection
• `/raidtime <time>` - Set raid duration
• `/captcha on/off` - Toggle CAPTCHA
• `/setflood <count>` - Set flood limit
• `/antiflood on/off` - Toggle flood protection

**Auto-Actions:**
• Deletes spam messages automatically
• Bans known spammers from CAS database
• Removes duplicate media
• Filters malicious links
            """,
            "buttons": [[InlineKeyboardButton("🔙 Back", callback_data="help_main")]]
        },
        "music": {
            "text": """
**🎵 Music Player Commands**

**Playback:**
• `/play <song name/URL>` - Play song in voice chat
• `/pause` - Pause current song
• `/resume` - Resume playback
• `/skip` - Skip to next song
• `/stop` - Stop playback and leave VC
• `/end` - End music session

**Queue Management:**
• `/queue` - Show current queue (max 10 songs)
• `/clearqueue` - Clear entire queue
• `/shuffle` - Shuffle queue

**Settings:**
• `/volume <1-200>` - Adjust volume
• `/repeat on/off` - Toggle repeat mode
• `/loop` - Loop current song

**Features:**
• High-quality audio streaming
• YouTube, Spotify support
• Direct URL playback
• Beautiful inline controls
• Queue system (up to 10 songs)
• Dark theme interface

**Note:** Userbot must be admin in group to play music
            """,
            "buttons": [[InlineKeyboardButton("🔙 Back", callback_data="help_main")]]
        },
        "welcome": {
            "text": """
**👋 Welcome & Greeting System**

**Commands:**
• `/welcome on/off` - Toggle welcome messages
• `/setwelcome <text>` - Set welcome message
• `/goodbye on/off` - Toggle goodbye messages
• `/setgoodbye <text>` - Set goodbye message
• `/cleanwelcome on/off` - Auto-delete old welcomes
• `/cleanservice on/off` - Delete service messages

**Variables:**
• `{user}` - Mention user
• `{first}` - First name
• `{last}` - Last name
• `{username}` - Username
• `{id}` - User ID
• `{chatname}` - Chat name
• `{count}` - Member count

**Features:**
• Custom welcome messages with media
• Goodbye messages
• Auto-delete after set time
• Silent join period for new members
• Button support in messages
            """,
            "buttons": [[InlineKeyboardButton("🔙 Back", callback_data="help_main")]]
        },
        "federation": {
            "text": """
**🔗 Federation System**

**Setup:**
• `/newfed <name>` - Create new federation
• `/delfed` - Delete federation
• `/joinfed <FedID>` - Join federation
• `/leavefed` - Leave federation

**Management:**
• `/fban <user> <reason>` - Federation ban
• `/unfban <user>` - Federation unban
• `/fpromote <user>` - Promote fed admin
• `/fdemote <user>` - Demote fed admin

**Info:**
• `/fedinfo` - Federation information
• `/fedadmins` - List fed admins
• `/fbanlist` - List federated bans
• `/fedstat <user>` - Check user fed ban status

**Features:**
• Cross-group ban sharing
• Hierarchical admin system
• Centralized spam management
• Multiple federation support
• Automated ban synchronization
            """,
            "buttons": [[InlineKeyboardButton("🔙 Back", callback_data="help_main")]]
        },
        "filters": {
            "text": """
**🔍 Filter & Content Control**

**Blacklist:**
• `/addblacklist <word>` - Add to blacklist
• `/rmblacklist <word>` - Remove from blacklist
• `/blacklist` - Show blacklist
• `/blacklistmode <mode>` - Set action (ban/mute/kick/warn)

**Locks:**
• `/lock <type>` - Lock message type
• `/unlock <type>` - Unlock message type
• `/locks` - Show current locks

**Lock Types:**
messages, media, stickers, gifs, videos, photos, audio, voice, documents, links, urls, buttons, forward, inline, polls, invites, pins

**Custom Filters:**
• `/filter <keyword> <reply>` - Add filter
• `/stop <keyword>` - Remove filter
• `/filters` - List all filters

**Features:**
• Regex pattern matching
• Media type filtering
• URL whitelist/blacklist
• Auto-delete violations
            """,
            "buttons": [[InlineKeyboardButton("🔙 Back", callback_data="help_main")]]
        },
        "nsfw": {
            "text": """
**🔞 NSFW Detection System**

**Commands:**
• `/nsfw on/off` - Toggle NSFW detection
• `/nsfwmode <mode>` - Set action (delete/ban/kick/mute)
• `/nsfwlog <channel>` - Set log channel

**Features:**
• AI-powered image analysis
• Video frame detection
• Automatic content removal
• User warning system
• 3-strike ban system
• Log channel reporting

**Detection:**
• Explicit images
• Adult content
• Inappropriate media
• Video analysis (frame-by-frame)

**Actions:**
1st violation: Warning + delete
2nd violation: Warning + delete
3rd violation: Ban + delete

**Privacy:**
All detected content is automatically deleted and not stored.
            """,
            "buttons": [[InlineKeyboardButton("🔙 Back", callback_data="help_main")]]
        },
        "admin": {
            "text": """
**⚙️ Admin & Management Tools**

**Logging:**
• `/log enable/disable` - Toggle logging
• `/setlog <channel>` - Set log channel
• `/logmode <modes>` - Set log categories

**Notes:**
• `/save <keyword> <text>` - Save note
• `/get <keyword>` - Get note
• `/notes` - List all notes
• `/clear <keyword>` - Delete note

**Rules:**
• `/setrules <text>` - Set group rules
• `/rules` - Display rules
• `/clearrules` - Remove rules

**Settings:**
• `/settings` - Group settings panel
• `/backup` - Backup group settings
• `/restore` - Restore from backup
• `/reload` - Reload admin list

**Info:**
• `/id` - Get user/chat ID
• `/info <user>` - Get user info
• `/stats` - Group statistics
• `/ping` - Check bot responsiveness

**Sudo System:**
• `/addsudo <user>` - Add sudo user
• `/rmsudo <user>` - Remove sudo user
• `/sudolist` - List sudo users

**Features:**
• Comprehensive logging
• Audit trail
• Backup/restore
• Permission management
            """,
            "buttons": [[InlineKeyboardButton("🔙 Back", callback_data="help_main")]]
        }
    }
    
    section = help_sections.get(data, help_sections["main"])
    
    await callback.edit_message_text(
        text=section["text"],
        reply_markup=InlineKeyboardMarkup(section["buttons"])
    )

# About Section
@app.on_callback_query(filters.regex("about"))
async def about_callback(client: Client, callback: CallbackQuery):
    about_text = """
**🤖 About Algora Bot**

**Version:** 1.0.0
**Framework:** Pyrogram + Py-Tgcalls

**Owners:**
• Owner 1: 7878477646
• Owner 2: 7813673601
• Owner 3: 8065110619
• Owner 4: 7059082455

**Features:**
✅ Advanced Moderation
✅ AI-Powered NSFW Detection
✅ High-Quality Music Streaming
✅ Anti-Spam Protection
✅ Federation System
✅ Custom Filters
✅ Welcome System
✅ And Much More!

**Support:**
Join our support group for help and updates.
    """
    
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("👥 Support", url="https://t.me/spiciiiii"),
            InlineKeyboardButton("📢 Updates", url="https://t.me/Titanzx")
        ],
        [InlineKeyboardButton("🔙 Back", callback_data="start")]
    ])
    
    await callback.edit_message_text(
        text=about_text,
        reply_markup=keyboard
    )

# Global Ban (GBAN) System
@app.on_message(filters.command("gban") & filters.user(OWNER_IDS + SUDO_USERS))
async def gban_user(client: Client, message: Message):
    user_id, reason = await extract_user_and_reason(message)
    
    if not user_id:
        await message.reply("❌ Please specify a user to gban!")
        return
    
    # Ban user globally in all groups where bot is admin
    banned_count = 0
    async for dialog in client.get_dialogs():
        if dialog.chat.type in ["group", "supergroup"]:
            try:
                await client.ban_chat_member(dialog.chat.id, user_id)
                banned_count += 1
            except:
                pass
    
    # Save to database
    await db.add_gban(user_id, reason, message.from_user.id)
    
    await message.reply(
        f"✅ **Globally Banned User**\n\n"
        f"**User ID:** `{user_id}`\n"
        f"**Reason:** {reason}\n"
        f"**Banned in:** {banned_count} groups"
    )

# Ungban Command
@app.on_message(filters.command("ungban") & filters.user(OWNER_IDS + SUDO_USERS))
async def ungban_user(client: Client, message: Message):
    user_id = await extract_user(message)
    
    if not user_id:
        await message.reply("❌ Please specify a user to ungban!")
        return
    
    # Remove from gban database
    await db.remove_gban(user_id)
    
    await message.reply(
        f"✅ **Removed Global Ban**\n\n"
        f"**User ID:** `{user_id}`\n"
        f"User can now join groups normally."
    )

# Sudo Management
@app.on_message(filters.command("addsudo") & filters.user(OWNER_IDS))
async def add_sudo(client: Client, message: Message):
    user_id = await extract_user(message)
    
    if not user_id:
        await message.reply("❌ Please specify a user!")
        return
    
    await db.add_sudo(user_id)
    SUDO_USERS.append(user_id)
    
    await message.reply(f"✅ Added user `{user_id}` to sudo list!")

@app.on_message(filters.command("rmsudo") & filters.user(OWNER_IDS))
async def remove_sudo(client: Client, message: Message):
    user_id = await extract_user(message)
    
    if not user_id:
        await message.reply("❌ Please specify a user!")
        return
    
    await db.remove_sudo(user_id)
    if user_id in SUDO_USERS:
        SUDO_USERS.remove(user_id)
    
    await message.reply(f"✅ Removed user `{user_id}` from sudo list!")

@app.on_message(filters.command("sudolist"))
async def sudo_list(client: Client, message: Message):
    text = "**👮 Sudo Users:**\n\n"
    for user_id in SUDO_USERS:
        try:
            user = await client.get_users(user_id)
            text += f"• {user.mention} (`{user_id}`)\n"
        except:
            text += f"• User `{user_id}`\n"
    
    await message.reply(text)

# Error Handler
@app.on_message(filters.all, group=-1)
async def error_handler(client: Client, message: Message):
    try:
        # Check for GBAN
        if message.from_user:
            if await db.is_gbanned(message.from_user.id):
                await message.chat.ban_member(message.from_user.id)
                await message.reply(
                    f"⛔ User {message.from_user.mention} is globally banned!"
                )
                return
        
        # Run other checks
        await antispam.check_message(message)
        await nsfw_detector.check_media(message)
        await filter_system.check_filters(message)
        
    except Exception as e:
        print(f"Error: {e}")

# Run Bot
async def main():
    await app.start()
    print("Bot started successfully!")
    
    # Start userbot for music
    try:
        await userbot.start()
        print("Userbot started for music!")
    except:
        print("Userbot failed to start. Music features may not work.")
    
    await idle()
    
    await app.stop()
    await userbot.stop()

if __name__ == "__main__":
    asyncio.run(main())
```
