import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
import yt_dlp

TOKEN = "YOUR_BOT_TOKEN"

# دانلود کردن ڤیدیۆ
def download_video(url, audio=False):
    ydl_opts = {
        'outtmpl': 'downloads/%(title)s.%(ext)s',
        'format': 'best'
    }

    if audio:
        ydl_opts.update({
            'format': 'bestaudio',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
            }]
        })

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)

# کاتێک لینک دەنێرێت
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text

    if "tiktok.com" in url:
        await update.message.reply_text("📥 Downloading TikTok video...")
        file_path = download_video(url)

        await update.message.reply_video(video=open(file_path, 'rb'))

    elif "youtube.com" in url or "youtu.be" in url:
        keyboard = [
            [
                InlineKeyboardButton("🎵 Audio", callback_data=f"audio|{url}"),
                InlineKeyboardButton("🎬 Video", callback_data=f"video|{url}")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text("Choose format:", reply_markup=reply_markup)

# هەڵبژاردنەکان
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    choice, url = query.data.split("|")

    await query.edit_message_text("⏳ Processing...")

    if choice == "audio":
        file_path = download_video(url, audio=True)
        await query.message.reply_audio(audio=open(file_path, 'rb'))

    else:
        file_path = download_video(url)
        await query.message.reply_video(video=open(file_path, 'rb'))

# دەستپێکردن
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Send me a TikTok or YouTube link!")

# main
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
app.add_handler(CallbackQueryHandler(button_handler))

print("Bot is running...")
app.run_polling()