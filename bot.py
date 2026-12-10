import os
import html
import asyncio
import logging
from aiohttp import web
from telegram import Update, ReactionTypeEmoji, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ChatJoinRequestHandler, MessageHandler, filters, ContextTypes

# Logging setup
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# Bot Token fetched from Render Environment Variables
BOT_TOKEN = os.environ.get("BOT_TOKEN", "8729316967:AAFr9jTHQPqA7RC6ClBZnQtPiPiFz3aq48w")

# /start command handler (Text-only with buttons)
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    start_text = (
        "🤖 <b>Auto Reaction Bot</b>\n\n"
        "I Automatically React To Every New Post In Your Channel With Emojis.\n\n"
        "<b>How To Use:</b>\n"
        "→ 1. Make Me Admin In Your Channel\n"
        "→ 2. Post A Message In Your Channel"
    )

    keyboard = [
        [
            InlineKeyboardButton("✚ 𝗔𝗱𝗱 𝗧𝗼 𝗖𝗵𝗮𝗻𝗻𝗲𝗹", url="https://t.me/AayushReactionBot?startchannel=true&admin=post_messages+edit_messages+delete_messages+invite_users+manage_chat+change_info"),
            InlineKeyboardButton("✚ 𝗔𝗱𝗱 𝗧𝗼 𝗚𝗿𝗼𝘂𝗽", url="https://t.me/AayushReactionBot?startgroup=true&admin=post_messages+edit_messages+delete_messages+invite_users+manage_chat+change_info")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        text=start_text,
        parse_mode="HTML",
        reply_markup=reply_markup
    )

# 1. Join Request handler (Does NOT auto-approve, only sends DM with button)
async def handle_join_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_join_request = update.chat_join_request
    if chat_join_request:
        user_id = chat_join_request.from_user.id
        first_name = html.escape(chat_join_request.from_user.first_name)
        chat_id = chat_join_request.chat.id

        try:
            welcome_message = (
                f"✅ <b>Hello {first_name}</b> 🎉\n"
                f"<b>You Are A PremiuM UseR Now 🧡</b>\n\n"
                f"Loss Recovery :- Join Now\n\n"
                f"Join Here 📌 (EXPIRE IN 5 MINUTES)"
            )

            keyboard = [
                [InlineKeyboardButton("📌 Join Channel Now", url="https://t.me/+x0YZDsvuy1tlN2Fl")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)

            await context.bot.send_message(
                chat_id=user_id, 
                text=welcome_message, 
                parse_mode="HTML",
                reply_markup=reply_markup
            )
            print(f"Sent welcome message to user {first_name} for join request in channel ID: {chat_id}")
            
        except Exception as e:
            print(f"Error sending welcome message on join request: {e}")

# 2. Auto-Reaction (❤️) on every new channel post
async def handle_channel_post(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.channel_post
    if message:
        try:
            await message.set_reaction(reaction=ReactionTypeEmoji("❤️"))
            print(f"Reaction sent to post ID {message.message_id} in channel ID: {message.chat.id}")
        except Exception as e:
            print(f"Error sending reaction: {e}")

# Dummy Web Server for Render
async def handle(request):
    return web.Response(text="Multi-channel bot is running 24x7!")

async def start_web_server():
    app = web.Application()
    app.add_routes([web.get("/", handle)])
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

async def main():
    application = Application.builder().token(BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(ChatJoinRequestHandler(handle_join_request))
    application.add_handler(MessageHandler(filters.ChatType.CHANNEL, handle_channel_post))

    print("Multi-channel bot starting...")
    
    await start_web_server()
    
    await application.initialize()
    await application.start()
    await application.updater.start_polling(drop_pending_updates=True)

    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())
