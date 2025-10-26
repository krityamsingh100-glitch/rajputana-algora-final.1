# config.py - Configuration File

```python
import os

# Bot Configuration
BOT_TOKEN = "8049587538:AAGu-BP1Y0wmwA_uElx3iGV0mtTXKjRhFWQ"
BOT_USERNAME = "AlgoraBot"  # Change this to your bot's username

# API Credentials for Userbot (Music)
API_ID = 23357672
API_HASH = "4cc7c7b793426e5ffdc3a75dadfd6223"

# Owner IDs
OWNER_IDS = [7878477646, 7813673601, 8065110619, 7059082455]

# Sudo Users (can be modified via commands)
SUDO_USERS = []

# Support Links
SUPPORT_GROUP = "https://t.me/spiciiiii"
UPDATES_CHANNEL = "https://t.me/Titanzx"

# Start Video
START_VIDEO_URL = "https://files.catbox.moe/tsmp67.mp4"

# Database Configuration
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///algora.db")

# Redis Configuration (for caching)
REDIS_URL = os.environ.get("REDIS_URL", None)

# Log Channel (optional)
LOG_CHANNEL = os.environ.get("LOG_CHANNEL", None)

# Anti-Spam Settings
FLOOD_LIMIT = 5  # Messages per user
FLOOD_TIME = 10  # Seconds

# CAPTCHA Settings
CAPTCHA_TIMEOUT = 120  # Seconds
CAPTCHA_MODE = "button"  # button, math, image

# NSFW Detection Settings
NSFW_ENABLED = True
NSFW_THRESHOLD = 0.7  # 70% confidence
NSFW_WARNINGS = 3  # Strikes before ban

# Music Player Settings
MUSIC_QUEUE_LIMIT = 10
MUSIC_DOWNLOAD_DIR = "downloads/"
DEFAULT_VOLUME = 100

# Federation Settings
MAX_FEDS_PER_CHAT = 5

# Welcome Settings
WELCOME_MUTE_TIME = 60  # Seconds before new members can talk
AUTO_DELETE_WELCOME = 300  # Seconds (5 minutes)

# CAS API
CAS_API_URL = "https://api.cas.chat/check"

# File Paths
TEMP_DIR = "temp/"
LOGS_DIR = "logs/"

# Create directories if they don't exist
os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)
os.makedirs(MUSIC_DOWNLOAD_DIR, exist_ok=True)

# Logging Configuration
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{LOGS_DIR}/bot.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
```

# requirements.txt

```txt
pyrogram>=2.0.106
TgCrypto>=1.2.5
py-tgcalls>=3.0.0.dev24
aiohttp>=3.9.1
aiofiles>=23.2.1
python-dotenv>=1.0.0
sqlalchemy>=2.0.23
aiosqlite>=0.19.0
redis>=5.0.1
Pillow>=10.1.0
opencv-python>=4.8.1
yt-dlp>=2023.11.16
ffmpeg-python>=0.2.0
requests>=2.31.0
beautifulsoup4>=4.12.2
lxml>=4.9.3
psutil>=5.9.6
motor>=3.3.2
pymongo>=4.6.0
python-telegram-bot>=20.7
pytube>=15.0.0
youtube-search-python>=1.6.6
spotdl>=4.2.1
aioredis>=2.0.1
dnspython>=2.4.2
validators>=0.22.0
pydantic>=2.5.2
httpx>=0.25.2
```

# Procfile

```txt
worker: python bot.py
```

# runtime.txt

```txt
python-3.11.7
```

# .gitignore

```txt
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# Temporary files
temp/
downloads/
logs/
*.log

# Database
*.db
*.sqlite
*.sqlite3

# Session files
*.session
*.session-journal

# Environment
.env
config_local.py

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
```

# README.md

```markdown
# 🤖 Algora Bot - Ultimate Telegram Group Manager

<div align="center">
  <img src="https://img.shields.io/badge/Pyrogram-2.0-blue.svg" alt="Pyrogram">
  <img src="https://img.shields.io/badge/Python-3.11-green.svg" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License">
</div>

## 📋 Features

### 🛡️ Core Moderation
- **Ban/Mute/Kick** - Permanent and temporary actions
- **Silent Actions** - Moderate without notifications
- **Delete + Action** - Remove message and take action simultaneously
- **User Restrictions** - Fine-grained permission control
- **Warning System** - 3-strike system with auto-actions

### 🚫 Anti-Spam Protection
- **CAPTCHA Verification** - Button, math, and image-based
- **Spam Detection** - AI-powered message analysis
- **Flood Control** - Rate limiting per user
- **Link Filtering** - URL whitelist/blacklist
- **CAS Integration** - Known spammer database
- **Duplicate Media Detection** - Block repeated content
- **Anti-Raid Mode** - Protect against mass joins

### 🎵 Music Player
- **High-Quality Streaming** - HD audio in voice chats
- **YouTube Support** - Play any YouTube video
- **Queue System** - Up to 10 songs
- **Playback Controls** - Play, pause, skip, volume
- **Dark Theme UI** - Beautiful inline controls
- **Spotify Support** - Coming soon

### 👋 Welcome & Greeting
- **Custom Messages** - Text, media, buttons
- **Auto-Delete** - Clean chat automatically
- **Silent Join** - Mute new members initially
- **Goodbye Messages** - Farewell departing members
- **Variables Support** - Dynamic user info

### 🔗 Federation System
- **Cross-Group Bans** - Ban in one, applies to all
- **Admin Hierarchy** - Owner, Super Admin, Fed Admin
- **Centralized Management** - Control multiple groups
- **Fed Stats** - Track bans and activity

### 🔞 NSFW Detection
- **AI-Powered** - Advanced image analysis
- **Video Detection** - Frame-by-frame scanning
- **Auto-Removal** - Instant content deletion
- **3-Strike System** - Progressive enforcement
- **Privacy-Focused** - No content storage

### 🔍 Content Filters
- **Blacklist** - Ban specific words/phrases
- **Locks** - Control message types
- **Custom Filters** - Automated responses
- **Regex Support** - Advanced pattern matching
- **Media Filters** - Control all media types

### ⚙️ Admin Tools
- **Logging** - Comprehensive audit trail
- **Backup/Restore** - Save group settings
- **Notes System** - Store important info
- **Rules** - Display group rules
- **Statistics** - Group analytics
- **Sudo System** - Elevated permissions

## 🚀 Deployment

### Heroku Deployment (Recommended)

1. **Fork this repository**

2. **Create Heroku App**
   ```bash
   heroku create your-app-name
   ```

3. **Set Config Vars** in Heroku Dashboard:
   - `BOT_TOKEN`: Your bot token
   - `API_ID`: Your API ID
   - `API_HASH`: Your API hash
   - `DATABASE_URL`: PostgreSQL URL (auto-added)
   - `REDIS_URL`: Redis URL (optional)

4. **Deploy from GitHub**
   - Go to Heroku Dashboard → Deploy tab
   - Connect to GitHub
   - Select repository
   - Enable Automatic Deploys
   - Click "Deploy Branch"

5. **Scale Worker**
   ```bash
   heroku ps:scale worker=1
   ```

### Manual Deployment

1. **Clone Repository**
   ```bash
   git clone https://github.com/yourusername/algora-bot.git
   cd algora-bot
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure**
   - Edit `config.py` with your credentials

4. **Run Bot**
   ```bash
   python bot.py
   ```

## 📝 Configuration

Edit `config.py`:

```python
BOT_TOKEN = "your_bot_token"
API_ID = your_api_id
API_HASH = "your_api_hash"
OWNER_IDS = [your_user_id]
```

## 📚 Commands

### Moderation
- `/ban` - Ban user
- `/mute` - Mute user
- `/kick` - Kick user
- `/warn` - Warn user
- `/promote` - Promote to admin
- `/demote` - Demote from admin

### Music
- `/play <song>` - Play music
- `/pause` - Pause playback
- `/resume` - Resume playback
- `/skip` - Skip song
- `/queue` - Show queue

### Admin
- `/settings` - Group settings
- `/backup` - Backup settings
- `/restore` - Restore settings
- `/log` - Toggle logging
- `/stats` - Group statistics

### Federation
- `/newfed <name>` - Create federation
- `/fban <user>` - Fed ban user
- `/unfban <user>` - Remove fed ban

[Full command list in bot help menu]

## 🤝 Support

- **Support Group**: [@spiciiiii](https://t.me/spiciiiii)
- **Updates Channel**: [@Titanzx](https://t.me/Titanzx)

## 👥 Owners

- Owner 1: 7878477646
- Owner 2: 7813673601
- Owner 3: 8065110619
- Owner 4: 7059082455

## 📄 License

This project is licensed under the MIT License.

## 🙏 Credits

- **Pyrogram** - MTProto framework
- **Py-Tgcalls** - Voice chat support
- **yt-dlp** - YouTube downloads

## ⚠️ Disclaimer

This bot is for educational purposes. Use responsibly and comply with Telegram's Terms of Service.

---

Made with ❤️ by Algora Team
```
