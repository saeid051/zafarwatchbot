from telegram import Update
from telegram.ext import Application, CommandHandler

TOKEN = "9156083535:AAH0AKuyh3UM6CHIgLsXXaIanWjHpwUD-tg"

async def start(update: Update, context):
    await update.message.reply_text("Hello! Bot is working!")

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
print("Bot running...")
app.run_polling()
