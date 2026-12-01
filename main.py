import requests
from telegram import Update
from telegram.ext import Application, CommandHandler

TOKEN = "9113344339:AAFa8qO6hucx5-5VVMyfMCyvV3lRHKuWTC4"
user_bounds = {}

def get_usd_rate():
    try:
        url = "https://open.er-api.com/v6/latest/USD"
        response = requests.get(url, timeout=10)
        data = response.json()
        rub_rate = data["rates"]["RUB"]
        return round(rub_rate, 2)
    except Exception as e:
        print(f"Ошибка: {e}")
        return None

async def start(update: Update, context):
    await update.message.reply_text(
        "🤖 Бот для отслеживания курса доллара\n\n"
        "/rate - показать текущий курс\n"
        "/set 85 95 - установить границы\n"
        "/check - проверить курс\n"
        "/my_bounds - мои границы\n"
        "/help - помощь"
    )

async def help_command(update: Update, context):
    await update.message.reply_text(
        "Доступные команды:\n"
        "/rate - курс доллара\n"
        "/set НИЖНЯЯ ВЕРХНЯЯ - установить границы\n"
        "/my_bounds - показать сохранённые границы\n"
        "/check - сравнить курс с границами\n"
        "/start - приветствие\n"
        "/help - эта справка"
    )

async def rate(update: Update, context):
    await update.message.reply_text("🔄 Получаю курс...")
    rate = get_usd_rate()
    if rate:
        await update.message.reply_text(f"💵 Курс доллара: {rate} ₽")
    else:
        await update.message.reply_text("❌ Не удалось получить курс")

async def set_bounds(update: Update, context):
    user_id = update.message.from_user.id
    args = context.args

    if len(args) != 2:
        await update.message.reply_text("Формат: `/set 85 95`", parse_mode="Markdown")
        return

    try:
        lower = float(args[0])
        upper = float(args[1])

        if lower >= upper:
            await update.message.reply_text("Нижняя граница должна быть меньше верхней")
            return

        user_bounds[user_id] = (lower, upper)
        await update.message.reply_text(f"✅ Границы установлены: {lower} - {upper} ₽")

    except ValueError:

        await update.message.reply_text("Ошибка. Введите числа, например: `/set 85 95`", parse_mode="Markdown")


async def my_bounds(update: Update, context):
    user_id = update.message.from_user.id

    if user_id in user_bounds:
        lower, upper = user_bounds[user_id]
        await update.message.reply_text(f"📊 Ваши границы: {lower} - {upper} ₽")
    else:
        await update.message.reply_text("⚠️ Границы не установлены. Используйте /set")

async def check(update: Update, context):
    user_id = update.message.from_user.id

    await update.message.reply_text("🔄 Проверяю курс...")

    rate = get_usd_rate()
    if not rate:
        await update.message.reply_text("❌ Не удалось получить курс")
        return

    if user_id not in user_bounds:
        await update.message.reply_text(f"💰 Курс: {rate} ₽\nГраницы не установлены. Используйте /set")
        return

    lower, upper = user_bounds[user_id]

    if rate < lower:
        await update.message.reply_text(f"🚨 Курс {rate} ₽ опустился ниже {lower} ₽!")
    elif rate > upper:
        await update.message.reply_text(f"🚨 Курс {rate} ₽ поднялся выше {upper} ₽!")
    else:
        await update.message.reply_text(f"✅ Курс {rate} ₽ в норме (ваши границы: {lower}-{upper})")


def main():

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("rate", rate))
    app.add_handler(CommandHandler("set", set_bounds))
    app.add_handler(CommandHandler("my_bounds", my_bounds))
    app.add_handler(CommandHandler("check", check))

    print("=" * 40)
    print("🤖 Бот запущен и работает!")
    print("👉 Откройте Telegram и напишите /start")
    print("=" * 40)

    app.run_polling()

if __name__ == "__main__":
    main()