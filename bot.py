import os
import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, ConversationHandler, filters
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

ENTER_SHORT, ENTER_LONG = range(2)

def calc_spread(short_price: float, long_price: float) -> dict:
    spread_abs = short_price - long_price
    spread_pct = (spread_abs / long_price) * 100
    return {
        "short_price": short_price,
        "long_price": long_price,
        "spread_abs": spread_abs,
        "spread_pct": spread_pct,
    }

def format_result(data: dict) -> str:
    profitable = data["spread_abs"] > 0
    sign = "+" if data["spread_abs"] >= 0 else ""
    return (
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📊 *Результат розрахунку спреду*\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🔴 *Шорт:* `{data['short_price']:,.4f}` USDT\n"
        f"🟢 *Лонг:* `{data['long_price']:,.4f}` USDT\n\n"
        f"💰 *Спред:* `{sign}{data['spread_abs']:,.4f}` USDT\n"
        f"📈 *Відсоток:* `{sign}{data['spread_pct']:.4f}%`\n\n"
        f"{'✅ Позиція вигідна — шорт вище лонгу' if profitable else '⚠️ Шорт нижче лонгу — позиція збиткова'}\n"
        f"━━━━━━━━━━━━━━━━━━━━━"
    )

def main_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔢 Порахувати спред", callback_data="calc")],
        [InlineKeyboardButton("ℹ️ Як це працює?", callback_data="help")],
    ])

def cancel_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("❌ Скасувати", callback_data="cancel")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "👋 Привіт! Я *Spread Calculator Bot*\n\n"
        "Вводиш ціну шорту і лонгу — я рахую відсоток спреду! 🚀",
        parse_mode="Markdown",
        reply_markup=main_keyboard(),
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "calc":
        context.user_data.clear()
        await query.message.reply_text(
            "🔴 По якій ціні відкрив *Шорт*?\n\nВведи ціну (наприклад: `1.00`):",
            parse_mode="Markdown",
            reply_markup=cancel_keyboard(),
        )
        return ENTER_SHORT

    elif query.data == "help":
        await query.message.reply_text(
            "ℹ️ *Як це працює?*\n\n"
            "Ти відкриваєш дві позиції одночасно:\n"
            "🔴 *Шорт* — продаєш дорожче\n"
            "🟢 *Лонг* — купуєш дешевше\n\n"
            "*Формула:*\n"
            "`Спред (%) = (Шорт − Лонг) / Лонг × 100`\n\n"
            "📌 *Приклад:*\n"
            "Шорт = 1.00 USDT\n"
            "Лонг = 0.50 USDT\n"
            "Спред = `(1.00 − 0.50) / 0.50 × 100 = 50%` ✅",
            parse_mode="Markdown",
            reply_markup=main_keyboard(),
        )

    elif query.data == "cancel":
        context.user_data.clear()
        await query.message.reply_text(
            "❌ Скасовано.",
            reply_markup=main_keyboard(),
        )
        return ConversationHandler.END

async def enter_short(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().replace(",", ".")
    try:
        price = float(text)
        if price <= 0:
            raise ValueError
    except ValueError:
        await update.message.reply_text(
            "⚠️ Введи коректне число, наприклад: `1.00`",
            parse_mode="Markdown",
            reply_markup=cancel_keyboard(),
        )
        return ENTER_SHORT

    context.user_data["short_price"] = price
    await update.message.reply_text(
        f"🔴 Шорт: `{price:,.4f}` USDT ✅\n\n"
        f"🟢 Тепер введи ціну *Лонгу*:",
        parse_mode="Markdown",
        reply_markup=cancel_keyboard(),
    )
    return ENTER_LONG

async def enter_long(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().replace(",", ".")
    try:
        price = float(text)
        if price <= 0:
            raise ValueError
    except ValueError:
        await update.message.reply_text(
            "⚠️ Введи коректне число, наприклад: `0.50`",
            parse_mode="Markdown",
            reply_markup=cancel_keyboard(),
        )
        return ENTER_LONG

    short_price = context.user_data["short_price"]
    result = calc_spread(short_price, price)
    text_result = format_result(result)

    await update.message.reply_text(
        text_result,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔄 Новий розрахунок", callback_data="calc")],
            [InlineKeyboardButton("🏠 Головна", callback_data="home")],
        ]),
    )
    context.user_data.clear()
    return ConversationHandler.END

async def home_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data.clear()
    await query.message.reply_text("🏠 Головне меню:", reply_markup=main_keyboard())

async def cancel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("❌ Скасовано.", reply_markup=main_keyboard())
    return ConversationHandler.END

async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Скористайся кнопками нижче або напиши /start",
        reply_markup=main_keyboard(),
    )

async def main():
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise ValueError("Встанови змінну середовища BOT_TOKEN!")

    app = Application.builder().token(token).build()

    conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(button_handler, pattern="^calc$")],
        states={
            ENTER_SHORT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, enter_short),
                CallbackQueryHandler(button_handler, pattern="^cancel$"),
            ],
            ENTER_LONG: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, enter_long),
                CallbackQueryHandler(button_handler, pattern="^cancel$"),
            ],
        },
        fallbacks=[
            CommandHandler("cancel", cancel_command),
            CallbackQueryHandler(button_handler, pattern="^cancel$"),
        ],
        per_message=False,
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv)
    app.add_handler(CallbackQueryHandler(home_callback, pattern="^home$"))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown))

    logger.info("Бот запущено...")
    await app.initialize()
    await app.start()
    await app.updater.start_polling(allowed_updates=Update.ALL_TYPES)
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())
