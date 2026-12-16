import asyncio
import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

logging.basicConfig(format='%(asctime)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = "9156083535:AAH0AKuyh3UM6CHIgLsXXaIanWjHpwUD-tg"

system_status = {"is_monitoring": False, "start_time": None, "checks_count": 0, "last_check": None}

async def monitor_loop(context):
    while system_status["is_monitoring"]:
        system_status["checks_count"] += 1
        system_status["last_check"] = datetime.now().strftime("%H:%M:%S")
        logger.info("Check #%d done", system_status["checks_count"])
        await asyncio.sleep(60)

async def start(update, context):
    keyboard = [[InlineKeyboardButton("Status", callback_data="status"),
                 InlineKeyboardButton("Start", callback_data="start_watch")],
                [InlineKeyboardButton("Stop", callback_data="stop_watch")]]
    await update.message.reply_text("Hello! ZafarWatchBot is ready.", reply_markup=InlineKeyboardMarkup(keyboard))

async def status_cmd(update, context):
    uptime = "Unknown"
    if system_status["start_time"]:
        delta = datetime.now() - system_status["start_time"]
        h, rem = divmod(int(delta.total_seconds()), 3600)
        m, _ = divmod(rem, 60)
        uptime = f"{h}h {m}m"
    text = f"Status: {'ON' if system_status['is_monitoring'] else 'OFF'}\nUptime: {uptime}\nChecks: {system_status['checks_count']}"
    await update.message.reply_text(text)

async def button_handler(update, context):
    query = update.callback_query
    await query.answer()
    if query.data == "status":
        await status_cmd(update, context)
    elif query.data == "start_watch":
        if not system_status["is_monitoring"]:
            system_status["is_monitoring"] = True
            system_status["start_time"] = datetime.now()
            context.application.create_task(monitor_loop(context))
        await query.edit_message_text("Monitoring started!")
    elif query.data == "stop_watch":
        system_status["is_monitoring"] = False
        await query.edit_message_text("Monitoring stopped.")

def main():
    if not TOKEN:
        logger.error("No token!")
        return
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status_cmd))
    app.add_handler(CallbackQueryHandler(button_handler))
    logger.info("Bot is running...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
