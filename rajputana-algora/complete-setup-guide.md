# 🤖 Algora Bot - Complete Setup Instructions

## 📁 Repository Structure

Your GitHub repository should have this structure:

```
algora-bot/
├── bot.py                 # Main bot file
├── config.py             # Configuration
├── requirements.txt      # Dependencies
├── Procfile             # Heroku process file
├── runtime.txt          # Python version
├── app.json             # Heroku deploy config
├── .gitignore          # Git ignore file
├── README.md           # Documentation
├── DEPLOYMENT_GUIDE.md # Deployment instructions
├── QUICK_START.md      # Quick start guide
│
└── modules/            # Bot modules
    ├── __init__.py
    ├── moderation.py   # Moderation features
    ├── music.py        # Music player
    ├── antispam.py     # Anti-spam system
    ├── welcome.py      # Welcome system
    ├── federation.py   # Federation management
    ├── filters.py      # Content filters
    ├── nsfw.py         # NSFW detection
    ├── admin.py        # Admin tools
    ├── database.py     # Database operations
    └── helpers.py      # Helper functions
```

## 🚀 FASTEST DEPLOYMENT METHOD

### Option 1: GitHub + Heroku Auto-Deploy (Recommended)

1. **Create GitHub Repository**
   - Go to [GitHub](https://github.com/new)
   - Create new repository: `algora-bot`
   - Make it public or private

2. **Upload Files**
   - Upload all the files I provided to your repository
   - Organize them according to the structure above

3. **Deploy to Heroku**
   - Go to [Heroku Dashboard](https://dashboard.heroku.com)
   - Click "New" → "Create new app"
   - Name: `algora-bot-yourname`
   - Click "Create app"

4. **Connect GitHub**
   - Go to "Deploy" tab
   - Click "GitHub" under Deployment method
   - Search for `algora-bot`
   - Click "Connect"

5. **Configure Environment**
   - Go to "Settings" tab
   - Click "Reveal Config Vars"
   - Add these variables:
     ```
     BOT_TOKEN = 8049587538:AAGu-BP1Y0wmwA_uElx3iGV0mtTXKjRhFWQ
     API_ID = 23357672
     API_HASH = 4cc7c7b793426e5ffdc3a75dadfd6223
     ```

6. **Add Buildpacks**
   - In Settings, scroll to Buildpacks
   - Add Python: `heroku/python`
   - Add FFmpeg: `https://github.com/jonathanong/heroku-buildpack-ffmpeg-latest.git`

7. **Add Database**
   - Go to "Resources" tab
   - Search for "Heroku Postgres"
   - Select "Mini" plan (free)
   - Click "Submit Order Form"

8. **Deploy**
   - Go back to "Deploy" tab
   - Scroll to "Manual deploy"
   - Select branch: `main` or `master`
   - Click "Deploy Branch"
   - Wait 2-3 minutes

9. **Enable Worker**
   - Go to "Resources" tab
   - Toggle ON the `worker` dyno
   - Click "Confirm"

10. **Done!** Your bot is now live! 🎉

## ✅ Verify Deployment

1. Check logs:
   ```bash
   heroku logs --tail -a algora-bot-yourname
   ```

2. Test bot:
   - Open Telegram
   - Search for your bot
   - Send `/start`
   - You should see the intro video

## 🎵 Setup Music Features

For music to work, you need a userbot session:

1. **Generate Session**

Create `generate_session.py` on your computer:

```python
from pyrogram import Client

API_ID = 23357672
API_HASH = "4cc7c7b793426e5ffdc3a75dadfd6223"

app = Client("my_account", api_id=API_ID, api_hash=API_HASH)

with app:
    print(app.export_session_string())
```

2. **Run it**:
```bash
pip install pyrogram tgcrypto
python generate_session.py
```

3. **Login with your phone number**

4. **Copy the session string**

5. **Add to Heroku**:
   - Go to Settings → Config Vars
   - Add: `SESSION_STRING = your_session_string`

6. **Restart bot**:
   ```bash
   heroku restart -a algora-bot-yourname
   ```

## 📝 Configure Your Bot

### 1. Add Bot to Group

1. Open your Telegram group
2. Add your bot
3. Make it admin with ALL permissions

### 2. Configure Settings

Send these commands in your group:

```
/start - Initialize bot
/help - View all commands
/settings - Open settings panel
```

### 3. Enable Features

```
/welcome on - Enable welcome messages
/setwelcome Welcome {user}! - Set custom welcome
/nsfw on - Enable NSFW detection
/antiflood on - Enable flood protection
/captcha on - Enable CAPTCHA for new members
```

## 🎮 Test Features

### Test Moderation:
```
/ban @user - Ban a user
/mute @user - Mute a user
/warn @user - Warn a user
```

### Test Music:
```
/play Swag Sigma Music - Play music
/pause - Pause
/resume - Resume
/queue - Show queue
```

### Test Anti-Spam:
```
Send many messages quickly - Bot should ban
Post NSFW content - Bot should detect and remove
```

## 🔧 Customization

### Change Owner IDs

Edit `config.py`:
```python
OWNER_IDS = [7878477646, 7813673601, 8065110619, 7059082455]
```

### Change Support Links

```python
SUPPORT_GROUP = "https://t.me/spiciiiii"
UPDATES_CHANNEL = "https://t.me/Titanzx"
```

### Change Bot Username

```python
BOT_USERNAME = "YourBotUsername"
```

## 🆘 Troubleshooting

### Bot not responding?
```bash
heroku restart -a your-app-name
heroku logs --tail -a your-app-name
```

### Music not working?
1. Check if userbot is admin
2. Verify session string is set
3. Restart bot

### Database errors?
```bash
heroku pg:reset DATABASE -a your-app-name --confirm your-app-name
heroku restart -a your-app-name
```

### Out of memory?
- Upgrade to Hobby dyno ($7/month)
- Or optimize by disabling some features

## 📊 Monitor Your Bot

### View logs:
```bash
heroku logs --tail -a your-app-name
```

### Check dyno status:
```bash
heroku ps -a your-app-name
```

### Check database:
```bash
heroku pg:info -a your-app-name
```

## 🔄 Update Your Bot

### Auto-update (if GitHub connected):
1. Make changes to your code
2. Push to GitHub
3. Enable auto-deploy in Heroku
4. Bot updates automatically!

### Manual update:
```bash
git add .
git commit -m "Update bot"
git push heroku main
```

## 📈 Scaling

### Free Tier:
- 550 hours/month
- Bot sleeps after 30 min inactivity
- Good for testing

### Hobby Dyno ($7/month):
- No sleep
- Better performance
- Recommended for production

To upgrade:
```bash
heroku ps:type hobby -a your-app-name
```

## 🎯 All Features Summary

✅ **Moderation**: Ban, mute, kick, warn
✅ **Anti-Spam**: CAPTCHA, flood control, CAS
✅ **Music**: HD streaming, queue, controls
✅ **Welcome**: Custom messages, auto-delete
✅ **Federation**: Cross-group bans
✅ **Filters**: Blacklist, locks, custom
✅ **NSFW**: AI detection, auto-remove
✅ **Admin**: Logging, notes, rules
✅ **GBAN**: Global ban system
✅ **Sudo**: Elevated permissions

## 📞 Support

- **Issues**: Report on GitHub
- **Support Group**: [@spiciiiii](https://t.me/spiciiiii)
- **Updates**: [@Titanzx](https://t.me/Titanzx)

## 🎉 You're All Set!

Your Algora Bot is now:
- ✅ Deployed on Heroku
- ✅ Connected to database
- ✅ Ready to moderate groups
- ✅ Playing music
- ✅ Protecting from spam
- ✅ Detecting NSFW content

**Enjoy your bot! 🤖**

---

## Quick Commands Reference

### Moderation
```
/ban - Ban user
/mute - Mute user
/kick - Kick user
/warn - Warn user
/promote - Make admin
/demote - Remove admin
```

### Music
```
/play - Play song
/pause - Pause
/resume - Resume
/skip - Skip song
/queue - Show queue
/stop - Stop and leave
```

### Admin
```
/settings - Settings
/backup - Backup
/restore - Restore
/log - Toggle logs
/stats - Statistics
```

### Federation
```
/newfed - Create fed
/fban - Fed ban
/unfban - Fed unban
/fedinfo - Fed info
```

### System
```
/start - Start bot
/help - Show help
/ping - Check status
/reload - Reload admins
```

---

**Made with ❤️ for Telegram**
