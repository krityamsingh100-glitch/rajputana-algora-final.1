# modules/database.py - Database Module

```python
import json
import asyncio
from typing import Dict, List, Optional
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from config import DATABASE_URL

Base = declarative_base()

class ChatSettings(Base):
    __tablename__ = 'chat_settings'
    
    chat_id = Column(Integer, primary_key=True)
    welcome_enabled = Column(Boolean, default=True)
    welcome_text = Column(Text)
    goodbye_enabled = Column(Boolean, default=False)
    nsfw_enabled = Column(Boolean, default=True)
    antiflood_enabled = Column(Boolean, default=True)
    antiraid_enabled = Column(Boolean, default=False)
    captcha_enabled = Column(Boolean, default=False)
    fed_id = Column(String)
    settings_json = Column(Text)

class GlobalBans(Base):
    __tablename__ = 'global_bans'
    
    user_id = Column(Integer, primary_key=True)
    reason = Column(Text)
    banned_by = Column(Integer)
    banned_at = Column(DateTime, default=datetime.now)

class Federations(Base):
    __tablename__ = 'federations'
    
    fed_id = Column(String, primary_key=True)
    fed_name = Column(String)
    owner_id = Column(Integer)
    created_at = Column(DateTime, default=datetime.now)
    admins_json = Column(Text)
    bans_json = Column(Text)

class SudoUsers(Base):
    __tablename__ = 'sudo_users'
    
    user_id = Column(Integer, primary_key=True)
    added_by = Column(Integer)
    added_at = Column(DateTime, default=datetime.now)

class Database:
    def __init__(self):
        self.engine = create_engine(DATABASE_URL)
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
    
    # Chat Settings
    async def get_chat_settings(self, chat_id: int) -> dict:
        settings = self.session.query(ChatSettings).filter_by(chat_id=chat_id).first()
        if settings:
            base_settings = {
                'welcome_enabled': settings.welcome_enabled,
                'welcome_text': settings.welcome_text,
                'goodbye_enabled': settings.goodbye_enabled,
                'nsfw_enabled': settings.nsfw_enabled,
                'antiflood_enabled': settings.antiflood_enabled,
                'antiraid_enabled': settings.antiraid_enabled,
                'captcha_enabled': settings.captcha_enabled,
                'fed_id': settings.fed_id
            }
            if settings.settings_json:
                base_settings.update(json.loads(settings.settings_json))
            return base_settings
        return {}
    
    async def update_chat_settings(self, chat_id: int, **kwargs):
        settings = self.session.query(ChatSettings).filter_by(chat_id=chat_id).first()
        if not settings:
            settings = ChatSettings(chat_id=chat_id)
            self.session.add(settings)
        
        for key, value in kwargs.items():
            if hasattr(settings, key):
                setattr(settings, key, value)
        
        self.session.commit()
    
    # Global Bans
    async def add_gban(self, user_id: int, reason: str, banned_by: int):
        gban = GlobalBans(user_id=user_id, reason=reason, banned_by=banned_by)
        self.session.merge(gban)
        self.session.commit()
    
    async def remove_gban(self, user_id: int):
        self.session.query(GlobalBans).filter_by(user_id=user_id).delete()
        self.session.commit()
    
    async def is_gbanned(self, user_id: int) -> bool:
        return self.session.query(GlobalBans).filter_by(user_id=user_id).first() is not None
    
    async def get_gban_info(self, user_id: int) -> Optional[dict]:
        gban = self.session.query(GlobalBans).filter_by(user_id=user_id).first()
        if gban:
            return {
                'user_id': gban.user_id,
                'reason': gban.reason,
                'banned_by': gban.banned_by,
                'banned_at': gban.banned_at
            }
        return None
    
    # Sudo Users
    async def add_sudo(self, user_id: int, added_by: int = None):
        sudo = SudoUsers(user_id=user_id, added_by=added_by)
        self.session.merge(sudo)
        self.session.commit()
    
    async def remove_sudo(self, user_id: int):
        self.session.query(SudoUsers).filter_by(user_id=user_id).delete()
        self.session.commit()
    
    async def get_sudo_users(self) -> List[int]:
        users = self.session.query(SudoUsers).all()
        return [user.user_id for user in users]
    
    # Federation
    async def create_federation(self, fed_id: str, fed_name: str, owner_id: int):
        fed = Federations(fed_id=fed_id, fed_name=fed_name, owner_id=owner_id)
        self.session.add(fed)
        self.session.commit()
    
    async def get_federation(self, fed_id: str) -> Optional[dict]:
        fed = self.session.query(Federations).filter_by(fed_id=fed_id).first()
        if fed:
            return {
                'fed_id': fed.fed_id,
                'fed_name': fed.fed_name,
                'owner_id': fed.owner_id,
                'admins': json.loads(fed.admins_json) if fed.admins_json else [],
                'bans': json.loads(fed.bans_json) if fed.bans_json else []
            }
        return None
```

# modules/helpers.py - Helper Functions

```python
from pyrogram.types import Message
from typing import Optional, Tuple

async def extract_user(message: Message) -> Optional[int]:
    """Extract user ID from message"""
    user_id = None
    
    # Reply to user
    if message.reply_to_message:
        user_id = message.reply_to_message.from_user.id
    
    # User ID in command
    elif len(message.command) > 1:
        arg = message.command[1]
        
        # Remove @ from username
        if arg.startswith('@'):
            try:
                user = await message._client.get_users(arg)
                user_id = user.id
            except:
                pass
        
        # Direct ID
        elif arg.isdigit():
            user_id = int(arg)
    
    return user_id

async def extract_user_and_reason(message: Message) -> Tuple[Optional[int], str]:
    """Extract user ID and reason from message"""
    user_id = None
    reason = "No reason provided"
    
    # Reply to user
    if message.reply_to_message:
        user_id = message.reply_to_message.from_user.id
        
        # Reason is everything after command
        if len(message.command) > 1:
            reason = message.text.split(None, 1)[1]
    
    # User specified in command
    elif len(message.command) > 1:
        arg = message.command[1]
        
        # Username
        if arg.startswith('@'):
            try:
                user = await message._client.get_users(arg)
                user_id = user.id
            except:
                pass
        
        # User ID
        elif arg.isdigit():
            user_id = int(arg)
        
        # Reason is everything after user
        if len(message.command) > 2:
            reason = message.text.split(None, 2)[2]
    
    return user_id, reason

async def extract_time(time_str: str) -> Optional[int]:
    """Convert time string to seconds"""
    if not time_str:
        return None
    
    time_val = int(time_str[:-1])
    time_unit = time_str[-1].lower()
    
    multipliers = {
        'm': 60,
        'h': 3600,
        'd': 86400,
        'w': 604800
    }
    
    if time_unit in multipliers:
        return time_val * multipliers[time_unit]
    
    return None

def format_time(seconds: int) -> str:
    """Format seconds to human readable time"""
    if seconds < 60:
        return f"{seconds}s"
    elif seconds < 3600:
        return f"{seconds // 60}m"
    elif seconds < 86400:
        return f"{seconds // 3600}h"
    else:
        return f"{seconds // 86400}d"
```

# DEPLOYMENT_GUIDE.md

```markdown
# 🚀 Algora Bot - Complete Deployment Guide

## Prerequisites

Before deployment, ensure you have:

1. **Bot Token** - Get from [@BotFather](https://t.me/BotFather)
2. **API ID & Hash** - Get from [my.telegram.org](https://my.telegram.org)
3. **Heroku Account** - Sign up at [heroku.com](https://heroku.com)
4. **Git** - Install from [git-scm.com](https://git-scm.com)

## Step 1: Prepare Repository

### 1.1 Fork/Clone Repository

```bash
git clone https://github.com/yourusername/algora-bot.git
cd algora-bot
```

### 1.2 Update Configuration

Edit `config.py` and update:
- BOT_TOKEN
- API_ID
- API_HASH
- OWNER_IDS

## Step 2: Heroku Setup

### Method A: Deploy from GitHub (Recommended)

1. **Create Heroku App**
   - Go to [Heroku Dashboard](https://dashboard.heroku.com)
   - Click "New" → "Create new app"
   - Enter app name (e.g., `algora-bot`)
   - Choose region
   - Click "Create app"

2. **Connect GitHub**
   - Go to "Deploy" tab
   - Select "GitHub" as deployment method
   - Click "Connect to GitHub"
   - Search for your repository
   - Click "Connect"

3. **Add Config Vars**
   - Go to "Settings" tab
   - Click "Reveal Config Vars"
   - Add the following:

   ```
   BOT_TOKEN = your_bot_token
   API_ID = your_api_id
   API_HASH = your_api_hash
   ```

4. **Add Buildpacks**
   - In Settings, scroll to "Buildpacks"
   - Add Python buildpack
   - Add FFmpeg buildpack: `https://github.com/jonathanong/heroku-buildpack-ffmpeg-latest.git`

5. **Enable Automatic Deploys**
   - Go back to "Deploy" tab
   - Under "Automatic deploys", select your branch (main/master)
   - Click "Enable Automatic Deploys"

6. **Manual Deploy (First Time)**
   - Scroll to "Manual deploy"
   - Click "Deploy Branch"
   - Wait for deployment to complete

7. **Scale Worker**
   - Go to "Resources" tab
   - Toggle ON the `worker` dyno
   - Click "Confirm"

### Method B: Deploy via Heroku CLI

```bash
# Login to Heroku
heroku login

# Create Heroku app
heroku create algora-bot

# Add buildpacks
heroku buildpacks:add heroku/python
heroku buildpacks:add https://github.com/jonathanong/heroku-buildpack-ffmpeg-latest.git

# Set config vars
heroku config:set BOT_TOKEN="your_bot_token"
heroku config:set API_ID="your_api_id"
heroku config:set API_HASH="your_api_hash"

# Push to Heroku
git add .
git commit -m "Initial deployment"
git push heroku main

# Scale worker
heroku ps:scale worker=1

# Check logs
heroku logs --tail
```

## Step 3: Add PostgreSQL Database

```bash
# Add PostgreSQL addon
heroku addons:create heroku-postgresql:mini

# Check database URL
heroku config:get DATABASE_URL
```

## Step 4: Optional Addons

### Redis (for caching)

```bash
heroku addons:create heroku-redis:mini
```

## Step 5: Setup Userbot for Music

1. **Generate Session String**

Create a file `generate_session.py`:

```python
from pyrogram import Client

API_ID = 23357672
API_HASH = "4cc7c7b793426e5ffdc3a75dadfd6223"

with Client("userbot", api_id=API_ID, api_hash=API_HASH) as app:
    print(f"Session String: {app.export_session_string()}")
```

Run it:
```bash
python generate_session.py
```

2. **Add Session to Heroku**

```bash
heroku config:set SESSION_STRING="your_session_string"
```

## Step 6: Verify Deployment

1. Check logs:
```bash
heroku logs --tail
```

2. Test bot:
   - Open Telegram
   - Send `/start` to your bot
   - Bot should respond with intro video

## Step 7: Configure Bot

1. **Add bot to your group**
2. **Make bot admin** with these permissions:
   - Delete messages
   - Ban users
   - Pin messages
   - Manage voice chats
   - Add administrators

3. **Start using commands**:
   ```
   /help - View all commands
   /settings - Configure group settings
   ```

## Troubleshooting

### Bot not responding?

```bash
# Check if worker is running
heroku ps

# Restart worker
heroku ps:restart worker
```

### Database errors?

```bash
# Reset database
heroku pg:reset DATABASE_URL --confirm your-app-name
heroku restart
```

### Music not working?

1. Ensure userbot is admin in group
2. Check if userbot session is valid
3. Restart bot: `heroku restart`

### View logs:

```bash
heroku logs --tail -a your-app-name
```

## Updating Bot

### Auto-update (GitHub connected):
- Just push to GitHub
- Heroku will auto-deploy

### Manual update:
```bash
git add .
git commit -m "Update"
git push heroku main
```

## Performance Tips

1. **Use Hobby Dyno** ($7/month)
   - No sleep
   - Better performance

2. **Monitor Usage**:
   ```bash
   heroku ps -a your-app-name
   ```

3. **Check logs regularly**:
   ```bash
   heroku logs --tail
   ```

## Support

- Issues: [GitHub Issues](https://github.com/yourusername/algora-bot/issues)
- Support Group: [@spiciiiii](https://t.me/spiciiiii)
- Updates: [@Titanzx](https://t.me/Titanzx)

## Security Notes

⚠️ **Important:**
- Never share your bot token
- Never commit config.py to public repo
- Use environment variables for sensitive data
- Keep your session string private

## Next Steps

1. ✅ Deploy bot
2. ✅ Add to groups
3. ✅ Configure settings
4. ✅ Enable features
5. ✅ Join support group for help

---

**Congratulations! Your Algora Bot is now live! 🎉**
```
