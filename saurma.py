from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = "SAURMAHOUSEDNR"
ADMIN_ID = 123456789

# 🌯 MENU
PRODUCTS = {
    "classic": "🌯 Şaurma (adi) - 300₽",
    "baku": "🌯 Bakınski Şaurma - 400₽",
    "double": "🌯 Double Şaurma - 500₽",
}

user_state = {}


# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🌯 Menu", callback_data="menu")],
        [InlineKeyboardButton("📞 Əlaqə", callback_data="contact")],
    ]

    await update.message.reply_text(
        "🌯 Saurma Haus-a xoş gəlmisiniz 👋",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


# buttons
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    # MENU
    if data == "menu":
        keyboard = [
            [InlineKeyboardButton(text, callback_data=f"buy_{key}")]
            for key, text in PRODUCTS.items()
        ]

        await query.message.reply_text(
            "🌯 Menyu seçin:",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )

    # BUY
    elif data.startswith("buy_"):
        product_id = data.replace("buy_", "")
        user_state[query.from_user.id] = {"product": product_id}

        await query.message.reply_text("Adınızı yazın:")

    # CONTACT
    elif data == "contact":
        await query.message.reply_text("📞 Saurma Haus | @yourusername")


# text handler
async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    text = update.message.text

    if user_id not in user_state:
        await update.message.reply_text("Əvvəl menu seçin 🌯")
        return

    state = user_state[user_id]

    # name
    if "name" not in state:
        state["name"] = text
        await update.message.reply_text("Telefon nömrənizi yazın:")
        return

    # phone
    if "phone" not in state:
        state["phone"] = text

        product = PRODUCTS[state["product"]]

        await update.message.reply_text("✅ Sifariş qəbul edildi!")

        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=(
                "🆕 Yeni sifariş - Saurma Haus 🌯\n\n"
                f"Məhsul: {product}\n"
                f"Ad: {state['name']}\n"
                f"Telefon: {state['phone']}"
            ),
        )

        user_state.pop(user_id, None)


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))

    print("🌯 Saurma Haus bot işləyir...")
    app.run_polling()


