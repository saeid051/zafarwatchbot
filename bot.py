import os
import asyncio
import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
ADMIN_IDS = [int(x) for x in os.getenv('ADMIN_IDS', '0').split(',') if x.strip().isdigit()]

system_status = {'is_monitoring': False, 'start_time': None, 'checks_count': 0, 'last_check': None}

async def monitor_loop(context: ContextTypes.DEFAULT_TYPE):
    while system_status['is_monitoring']:
        system_status['checks_count'] += 1
        system_status['last_check'] = datetime.now().strftime("%H:%M:%S")
        logger.info(f"Check #{system_status['checks_count']} done.")
        await asyncio.sleep(60)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("📊 وضعیت", callback_data='status'),
                 InlineKeyboardButton("▶️ شروع", callback_data='start_watch')],
                [InlineKeyboardButton("⏹ توقف", callback_data='stop_watch')]]
    await update.message.reply_text(
        "سلام! به ZafarWatchBot خوش آمدید. 🤖\nاز دکمه‌های زیر استفاده کنید:",
        reply_markup=InlineKeyboardMarkup(keyboard))

async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uptime = "نامشخص"
    if system_status['start_time']:
        delta = datetime.now() - system_status['start_time']
        h, rem = divmod(int(delta.total_seconds()), 3600)
        m, _ = divmod(rem, 60)
        uptime = f"{h} ساعت و {m} دقیقه"
    text = (f"📊 *وضعیت سیستم*\n"
            f"🟢 فعال: {'بله' if system_status['is_monitoring'] else 'خیر'}\n"
            f"⏱ زمان فعالیت: {uptime}\n"
            f"🔍 تعداد بررسی: {system_status['checks_count']}")
    await update.message.reply_text(text, parse_mode='Markdown')

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == 'status':
        await status_cmd(update, context)
    elif query.data == 'start_watch':
        if not system_status['is_monitoring']:
            system_status['is_monitoring'] = True
            system_status['start_time'] = datetime.now()
            context.application.create_task(monitor_loop(context))
        await query.edit_message_text("✅ مانیتورینگ شروع شد!")
    elif query.data == 'stop_watch':
        system_status['is_monitoring'] = False
        await query.edit_message_text("⏹ مانیتورینگ متوقف شد.")

def main():
    if not TOKEN:
        logger.error("❌ TELEGRAM_BOT_TOKEN تنظیم نشده است.")
        return
    
    # ساخت event loop برای Python 3.14
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status_cmd))
    app.add_handler(CallbackQueryHandler(button_handler))
    logger.info("✅ ربات ZafarWatchBot در حال اجرا است...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
