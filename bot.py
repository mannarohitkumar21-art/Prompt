import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.getenv("7995316857:AAFsngz7zOXpcrMwK409mvJsNDdXIM-Dncw")
GOOGLE_API_KEY = os.getenv("AIzaSyBFHH8l0u_idF3_7P45Qhfw1AUschHuEn4")

CHANNELS = [
    "@yourchannel1",
    "@yourchannel2"
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Join Channel 1", url="https://t.me/telebot329")],
        [InlineKeyboardButton("Join Channel 2", url="https://t.me/+QZdKqHEVG-JmOWQ1")],
        [InlineKeyboardButton("WhatsApp Channel", url="https://whatsapp.com/channel/0029VbCErAdDuMRllTvYW02Z")],
        [InlineKeyboardButton("YouTube Channel", url="https://youtube.com/@telebot-y8m?si=6Ju9n-Hn5gs2NeUB")],
        [InlineKeyboardButton("✅ Claim", callback_data="claim")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "Please join all the channels below and then click Claim.",
        reply_markup=reply_markup
    )

async def check_join(user_id, bot):
    for channel in CHANNELS:
        member = await bot.get_chat_member(channel, user_id)
        if member.status in ["left", "kicked"]:
            return False
    return True

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if await check_join(user_id, context.bot):
        await query.message.reply_text(
            "Now type the topic you want a professional AI prompt for:"
        )
        context.user_data["ready"] = True
    else:
        await query.message.reply_text(
            "❌ You must join all required Telegram channels before claiming."
        )

async def generate_prompt(topic):
    url = f"https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash:generateContent?key={GOOGLE_API_KEY}"

    data = {
        "contents": [{
            "parts": [{
                "text": f"Create a high-level professional AI image or video generation prompt about: {topic}. Only output the final prompt without explanation."
            }]
        }]
    }

    response = requests.post(url, json=data)
    result = response.json()

    return result["candidates"][0]["content"]["parts"][0]["text"]

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("ready"):
        topic = update.message.text

        prompt = await generate_prompt(topic)

        await update.message.reply_text(prompt)

        context.user_data["ready"] = False
    else:
        await update.message.reply_text(
            "Click /start to begin and claim your prompt."
        )

app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button_handler))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

print("Bot is running...")
app.run_polling()
