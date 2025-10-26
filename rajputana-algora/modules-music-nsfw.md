# modules/music.py - Music Player Module

```python
import asyncio
import os
from pyrogram import Client, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from pytgcalls import PyTgCalls, StreamType
from pytgcalls.types import AudioPiped, AudioVideoPiped
from pytgcalls.exceptions import NoActiveGroupCall
import yt_dlp
from typing import Dict, List
from config import *

class MusicPlayer:
    def __init__(self, app: Client, userbot: Client):
        self.app = app
        self.userbot = userbot
        self.calls = PyTgCalls(userbot)
        self.queues: Dict[int, List] = {}
        self.now_playing: Dict[int, dict] = {}
        self.setup_handlers()
    
    async def start(self):
        await self.calls.start()
    
    def setup_handlers(self):
        @self.app.on_message(filters.command("play"))
        async def play_song(client, message: Message):
            await self._play_handler(message)
        
        @self.app.on_message(filters.command("pause"))
        async def pause_song(client, message: Message):
            await self._pause_handler(message)
        
        @self.app.on_message(filters.command("resume"))
        async def resume_song(client, message: Message):
            await self._resume_handler(message)
        
        @self.app.on_message(filters.command("skip"))
        async def skip_song(client, message: Message):
            await self._skip_handler(message)
        
        @self.app.on_message(filters.command("stop") | filters.command("end"))
        async def stop_song(client, message: Message):
            await self._stop_handler(message)
        
        @self.app.on_message(filters.command("queue"))
        async def show_queue(client, message: Message):
            await self._queue_handler(message)
        
        @self.app.on_callback_query(filters.regex("music_"))
        async def music_callback(client, callback: CallbackQuery):
            await self._callback_handler(callback)
    
    async def _play_handler(self, message: Message):
        chat_id = message.chat.id
        
        # Check if user is admin
        if not await self._is_admin(message):
            await message.reply("❌ Only admins can use music commands!")
            return
        
        # Get song query
        if len(message.command) < 2:
            await message.reply("❌ Please provide a song name or URL!\n\nUsage: `/play <song name or URL>`")
            return
        
        query = message.text.split(None, 1)[1]
        status_msg = await message.reply("🔍 Searching...")
        
        try:
            # Download audio
            song_info = await self._download_song(query)
            
            if not song_info:
                await status_msg.edit("❌ Couldn't find the song!")
                return
            
            # Add to queue
            if chat_id not in self.queues:
                self.queues[chat_id] = []
            
            if len(self.queues[chat_id]) >= MUSIC_QUEUE_LIMIT:
                await status_msg.edit(f"❌ Queue is full! Maximum {MUSIC_QUEUE_LIMIT} songs allowed.")
                return
            
            self.queues[chat_id].append(song_info)
            
            # If nothing is playing, start playback
            if chat_id not in self.now_playing:
                await self._start_playback(chat_id, status_msg)
            else:
                position = len(self.queues[chat_id])
                await status_msg.edit(
                    f"✅ **Added to Queue**\n\n"
                    f"🎵 **Song:** {song_info['title']}\n"
                    f"👤 **Artist:** {song_info['artist']}\n"
                    f"⏱️ **Duration:** {song_info['duration']}\n"
                    f"📊 **Position:** {position}/{len(self.queues[chat_id])}"
                )
        
        except Exception as e:
            await status_msg.edit(f"❌ Error: {str(e)}")
    
    async def _start_playback(self, chat_id: int, status_msg: Message):
        if not self.queues.get(chat_id):
            return
        
        song_info = self.queues[chat_id][0]
        self.now_playing[chat_id] = song_info
        
        try:
            # Join voice chat if not already joined
            await self.calls.join_group_call(
                chat_id,
                AudioPiped(song_info['file_path']),
                stream_type=StreamType().pulse_stream
            )
            
            # Create playback control panel
            keyboard = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("⏸️ Pause", callback_data=f"music_pause_{chat_id}"),
                    InlineKeyboardButton("⏭️ Skip", callback_data=f"music_skip_{chat_id}"),
                    InlineKeyboardButton("⏹️ Stop", callback_data=f"music_stop_{chat_id}")
                ],
                [
                    InlineKeyboardButton("🔽 Volume -", callback_data=f"music_vol_down_{chat_id}"),
                    InlineKeyboardButton("🔼 Volume +", callback_data=f"music_vol_up_{chat_id}")
                ],
                [
                    InlineKeyboardButton("📝 Queue", callback_data=f"music_queue_{chat_id}")
                ]
            ])
            
            await status_msg.edit(
                f"🎵 **Now Playing**\n\n"
                f"**Title:** {song_info['title']}\n"
                f"**Artist:** {song_info['artist']}\n"
                f"**Duration:** {song_info['duration']}\n"
                f"**Requested by:** {song_info['requester']}\n\n"
                f"🎧 Streaming in HD Quality",
                reply_markup=keyboard
            )
            
        except NoActiveGroupCall:
            await status_msg.edit("❌ No active voice chat! Please start a voice chat first.")
        except Exception as e:
            await status_msg.edit(f"❌ Error starting playback: {str(e)}")
    
    async def _pause_handler(self, message: Message):
        chat_id = message.chat.id
        
        if not await self._is_admin(message):
            await message.reply("❌ Only admins can control playback!")
            return
        
        try:
            await self.calls.pause_stream(chat_id)
            await message.reply("⏸️ Playback paused!")
        except Exception as e:
            await message.reply(f"❌ Error: {str(e)}")
    
    async def _resume_handler(self, message: Message):
        chat_id = message.chat.id
        
        if not await self._is_admin(message):
            await message.reply("❌ Only admins can control playback!")
            return
        
        try:
            await self.calls.resume_stream(chat_id)
            await message.reply("▶️ Playback resumed!")
        except Exception as e:
            await message.reply(f"❌ Error: {str(e)}")
    
    async def _skip_handler(self, message: Message):
        chat_id = message.chat.id
        
        if not await self._is_admin(message):
            await message.reply("❌ Only admins can control playback!")
            return
        
        if chat_id in self.queues and len(self.queues[chat_id]) > 1:
            self.queues[chat_id].pop(0)
            await message.reply("⏭️ Skipped! Playing next song...")
            await self._start_playback(chat_id, message)
        else:
            await message.reply("❌ No more songs in queue!")
            await self._stop_handler(message)
    
    async def _stop_handler(self, message: Message):
        chat_id = message.chat.id
        
        if not await self._is_admin(message):
            await message.reply("❌ Only admins can control playback!")
            return
        
        try:
            await self.calls.leave_group_call(chat_id)
            
            # Clear queue and now playing
            if chat_id in self.queues:
                del self.queues[chat_id]
            if chat_id in self.now_playing:
                del self.now_playing[chat_id]
            
            await message.reply("⏹️ Stopped playback and left voice chat!")
        except Exception as e:
            await message.reply(f"❌ Error: {str(e)}")
    
    async def _queue_handler(self, message: Message):
        chat_id = message.chat.id
        
        if chat_id not in self.queues or not self.queues[chat_id]:
            await message.reply("📝 Queue is empty!")
            return
        
        text = "🎵 **Music Queue**\n\n"
        
        for i, song in enumerate(self.queues[chat_id][:MUSIC_QUEUE_LIMIT], 1):
            status = "▶️" if i == 1 else f"{i}."
            text += f"{status} **{song['title']}** - {song['duration']}\n"
        
        total = len(self.queues[chat_id])
        if total > MUSIC_QUEUE_LIMIT:
            text += f"\n... and {total - MUSIC_QUEUE_LIMIT} more songs"
        
        await message.reply(text)
    
    async def _callback_handler(self, callback: CallbackQuery):
        data = callback.data.split("_")
        action = data[1]
        chat_id = int(data[2])
        
        # Check if user is admin
        member = await self.app.get_chat_member(chat_id, callback.from_user.id)
        if member.status not in ["creator", "administrator"]:
            await callback.answer("❌ Only admins can control playback!", show_alert=True)
            return
        
        if action == "pause":
            await self.calls.pause_stream(chat_id)
            await callback.answer("⏸️ Paused!")
        
        elif action == "resume":
            await self.calls.resume_stream(chat_id)
            await callback.answer("▶️ Resumed!")
        
        elif action == "skip":
            if chat_id in self.queues and len(self.queues[chat_id]) > 1:
                self.queues[chat_id].pop(0)
                await self._start_playback(chat_id, callback.message)
                await callback.answer("⏭️ Skipped!")
            else:
                await callback.answer("❌ No more songs!")
        
        elif action == "stop":
            await self.calls.leave_group_call(chat_id)
            if chat_id in self.queues:
                del self.queues[chat_id]
            if chat_id in self.now_playing:
                del self.now_playing[chat_id]
            await callback.message.edit("⏹️ Stopped!")
            await callback.answer()
        
        elif action == "queue":
            await self._queue_handler(callback.message)
            await callback.answer()
    
    async def _download_song(self, query: str) -> dict:
        """Download song using yt-dlp"""
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': f'{MUSIC_DOWNLOAD_DIR}%(title)s.%(ext)s',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '320',
            }],
            'quiet': True,
            'no_warnings': True,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Search if not a URL
                if not query.startswith('http'):
                    search_results = ydl.extract_info(f"ytsearch:{query}", download=False)
                    if search_results and 'entries' in search_results:
                        info = search_results['entries'][0]
                    else:
                        return None
                else:
                    info = ydl.extract_info(query, download=False)
                
                # Download
                ydl.download([info['webpage_url']])
                
                # Get file path
                file_path = ydl.prepare_filename(info)
                file_path = file_path.rsplit('.', 1)[0] + '.mp3'
                
                return {
                    'title': info.get('title', 'Unknown'),
                    'artist': info.get('uploader', 'Unknown'),
                    'duration': self._format_duration(info.get('duration', 0)),
                    'file_path': file_path,
                    'thumbnail': info.get('thumbnail'),
                    'url': info.get('webpage_url'),
                    'requester': None
                }
        
        except Exception as e:
            print(f"Download error: {e}")
            return None
    
    def _format_duration(self, seconds: int) -> str:
        """Format duration in MM:SS"""
        minutes = seconds // 60
        seconds = seconds % 60
        return f"{minutes}:{seconds:02d}"
    
    async def _is_admin(self, message: Message) -> bool:
        """Check if user is admin"""
        try:
            member = await self.app.get_chat_member(message.chat.id, message.from_user.id)
            return member.status in ["creator", "administrator"]
        except:
            return False
```

# modules/nsfw.py - NSFW Detection Module

```python
import os
import cv2
import requests
from PIL import Image
from pyrogram import Client, filters
from pyrogram.types import Message
from config import *
from modules.database import Database

class NSFWDetector:
    def __init__(self, app: Client, db: Database):
        self.app = app
        self.db = db
        self.warnings = {}  # {user_id: {chat_id: count}}
    
    async def check_media(self, message: Message):
        """Check media for NSFW content"""
        if not NSFW_ENABLED:
            return
        
        chat_id = message.chat.id
        user_id = message.from_user.id if message.from_user else None
        
        if not user_id:
            return
        
        # Check if NSFW detection is enabled for this chat
        chat_settings = await self.db.get_chat_settings(chat_id)
        if not chat_settings.get('nsfw_enabled', True):
            return
        
        is_nsfw = False
        
        # Check photo
        if message.photo:
            is_nsfw = await self._check_image(message)
        
        # Check video
        elif message.video:
            is_nsfw = await self._check_video(message)
        
        # Check document (images)
        elif message.document and message.document.mime_type and 'image' in message.document.mime_type:
            is_nsfw = await self._check_image(message)
        
        if is_nsfw:
            await self._handle_nsfw_violation(message, chat_id, user_id)
    
    async def _check_image(self, message: Message) -> bool:
        """Check if image contains NSFW content"""
        try:
            # Download image
            file_path = await message.download(f"{TEMP_DIR}{message.id}.jpg")
            
            # Use NSFW detection API or local model
            # For this example, we'll use a simple API call
            is_nsfw = await self._analyze_image(file_path)
            
            # Clean up
            if os.path.exists(file_path):
                os.remove(file_path)
            
            return is_nsfw
        
        except Exception as e:
            print(f"NSFW check error: {e}")
            return False
    
    async def _check_video(self, message: Message) -> bool:
        """Check video frames for NSFW content"""
        try:
            # Download video
            file_path = await message.download(f"{TEMP_DIR}{message.id}.mp4")
            
            # Extract frames
            cap = cv2.VideoCapture(file_path)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Check every 30th frame
            is_nsfw = False
            for i in range(0, frame_count, 30):
                cap.set(cv2.CAP_PROP_POS_FRAMES, i)
                ret, frame = cap.read()
                
                if ret:
                    # Save frame temporarily
                    frame_path = f"{TEMP_DIR}frame_{i}.jpg"
                    cv2.imwrite(frame_path, frame)
                    
                    # Check frame
                    if await self._analyze_image(frame_path):
                        is_nsfw = True
                        os.remove(frame_path)
                        break
                    
                    os.remove(frame_path)
            
            cap.release()
            
            # Clean up
            if os.path.exists(file_path):
                os.remove(file_path)
            
            return is_nsfw
        
        except Exception as e:
            print(f"Video NSFW check error: {e}")
            return False
    
    async def _analyze_image(self, file_path: str) -> bool:
        """Analyze image for NSFW content using API"""
        try:
            # You can integrate with various NSFW detection APIs
            # For example: NudeNet, NSFW JS, or cloud APIs
            
            # Placeholder for actual API call
            # This should be replaced with your preferred NSFW detection service
            
            # Example with a hypothetical API:
            # response = requests.post(
            #     "https://api.nsfw-detector.com/analyze",
            #     files={'image': open(file_path, 'rb')}
            # )
            # result = response.json()
            # return result['nsfw_score'] > NSFW_THRESHOLD
            
            # For now, return False (implement actual detection)
            return False
        
        except Exception as e:
            print(f"Image analysis error: {e}")
            return False
    
    async def _handle_nsfw_violation(self, message: Message, chat_id: int, user_id: int):
        """Handle NSFW content violation"""
        # Delete the message
        try:
            await message.delete()
        except:
            pass
        
        # Update warnings
        if user_id not in self.warnings:
            self.warnings[user_id] = {}
        
        if chat_id not in self.warnings[user_id]:
            self.warnings[user_id][chat_id] = 0
        
        self.warnings[user_id][chat_id] += 1
        warning_count = self.warnings[user_id][chat_id]
        
        # Get user info
        try:
            user = await self.app.get_users(user_id)
            user_mention = user.mention
        except:
            user_mention = f"User {user_id}"
        
        # Take action based on warning count
        if warning_count >= NSFW_WARNINGS:
            # Ban user
            try:
                await self.app.ban_chat_member(chat_id, user_id)
                action_text = "banned"
            except:
                action_text = "should be banned (insufficient permissions)"
            
            alert_msg = await self.app.send_message(
                chat_id,
                f"🔞 **NSFW Content Detected!**\n\n"
                f"**User:** {user_mention}\n"
                f"**Action:** {action_text.capitalize()}\n"
                f"**Reason:** Posted NSFW content ({warning_count} violations)"
            )
            
            # Reset warnings
            self.warnings[user_id][chat_id] = 0
        
        else:
            # Warn user
            remaining = NSFW_WARNINGS - warning_count
            alert_msg = await self.app.send_message(
                chat_id,
                f"⚠️ **NSFW Content Detected!**\n\n"
                f"**User:** {user_mention}\n"
                f"**Warning:** {warning_count}/{NSFW_WARNINGS}\n"
                f"**Remaining chances:** {remaining}\n\n"
                f"Posting NSFW content will result in a ban!"
            )
        
        # Auto-delete alert after 10 seconds
        await asyncio.sleep(10)
        try:
            await alert_msg.delete()
        except:
            pass
```
