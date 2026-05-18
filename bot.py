import asyncio
import os
from threading import Thread
from flask import Flask
from telegram import Bot
from telegram.ext import Application, CommandHandler

TOKEN = "8998826977:AAHR0wR0BWPIl-nrSK42tk5_MgvIfoA15Vo"  # <--- REPLACE THIS with your real token

# Dummy slot checker (replace later with real BLS check)
async def check_slots():
    import random
    return random.random() < 0.01  # 1% chance per minute

subscribers = set()
SUB_FILE = "subscribers.txt"

def load_subs():
    if os.path.exists(SUB_FILE):
        with open(SUB_FILE, "r") as f:
            return set(f.read().splitlines())
    return set()

def save_subs():
    with open(SUB_FILE, "w") as f:
        f.write("\n".join(subscribers))

async def periodic_check(app):
    while True:
        if await check_slots():
            for chat_id in subscribers:
                await app.bot.send_message(chat_id, "🚨 TEST: Slot detected! (dummy)")
        await asyncio.sleep(60)

async def start(update, context):
    await update.message.reply_text("Bot is alive! Send /subscribe")

async def subscribe(update, context):
    chat_id = str(update.effective_chat.id)
    subscribers.add(chat_id)
    save_subs()
    await update.message.reply_text("Subscribed ✅")

async def unsubscribe(update, context):
    chat_id = str(update.effective_chat.id)
    subscribers.discard(chat_id)
    save_subs()
    await update.message.reply_text("Unsubscribed ❌")

# Flask web server for Render
flask_app = Flask(__name__)

@flask_app.route('/')
def health():
    return "Bot running"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    flask_app.run(host='0.0.0.0', port=port)

def run_bot():
    global subscribers
    subscribers = load_subs()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("subscribe", subscribe))
    app.add_handler(CommandHandler("unsubscribe", unsubscribe))
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.create_task(periodic_check(app))
    app.run_polling()

if __name__ == "__main__":
    Thread(target=run_flask).start()
    run_bot()
