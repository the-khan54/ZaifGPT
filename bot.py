import os
from dotenv import load_dotenv
from google import genai
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

# Load environment variables
load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Create Gemini client
client = genai.Client(api_key=GEMINI_API_KEY)

user_sessions = {}

SYSTEM_PROMPT = (
    "You are ZaifGPT. "
    "Behave like ChatGPT. "
    "Always respond in the same language as the user. "
    "Be intelligent and helpful."
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Hi! I'm ZaifGPT 🤖\n\n"
        "Made by Saif Ullah Jan — AI Engineer.\n\n"
        "Ask me anything!"
    )

async def clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_sessions[user_id] = SYSTEM_PROMPT
    await update.message.reply_text("✅ Conversation memory cleared.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_text = update.message.text

    if user_id not in user_sessions:
        user_sessions[user_id] = SYSTEM_PROMPT

    await update.effective_chat.send_action(ChatAction.TYPING)

    user_sessions[user_id] += f"\nUser: {user_text}"

    try:
        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=user_sessions[user_id],
        )
        reply = response.text
    except Exception as e:
        reply = f"Error: {e}"

    user_sessions[user_id] += f"\nAssistant: {reply}"

    await update.message.reply_text(reply)

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("clear", clear))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("ZaifGPT is running...")
    app.run_polling()

if __name__ == "__main__":
    main()