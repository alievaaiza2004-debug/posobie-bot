import os
import telebot
from telebot import types
 
# --- ВАШИ НАСТРОЙКИ ---
TOKEN = os.environ.get('TOKEN')
PAYMENT_TOKEN = os.environ.get('PAYMENT_TOKEN')
ADMIN_ID = 5382222253         # Ваш Telegram ID для уведомлений о продажах
 
TITLE = "Полное пособие по уходу за кошкой"
DESCRIPTION = "Большой PDF-гид + чек-лист и видео-бонус. Файл придёт сразу после оплаты."
PRICE_RUB = 1000              # Цена в рублях
COVER_NAME = 'cover.jpg'      # Имя картинки на GitHub
FILE_NAME = 'posobie.pdf'     # Имя PDF-файла на GitHub
# ----------------------
 
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
COVER_PATH = os.path.join(BASE_DIR, COVER_NAME)
FILE_PATH = os.path.join(BASE_DIR, FILE_NAME)
 
bot = telebot.TeleBot(TOKEN)
 
WELCOME_TEXT = """🐾 Хочешь знать, как правильно заботиться о своей кошке?
 
Я подготовила полное пособие по уходу за кошкой, в котором собрала всё самое важное:
 
💕 Питание и выбор корма
💕 Гигиена и уход
💕 Здоровье, прививки и паразиты
💕 Поведение и психология
💕 Подготовка дома и необходимые покупки
 
🎁 Бонусы: чек-лист товаров с Wildberries и видео по стрижке когтей!
 
Всё самое нужное — в одном пособии, чтобы твой пушистик был здоров и счастлив! 🐱
 
<b>1 000 ₽</b> вместо <s>2 500 ₽</s>
 
Забирай пособие и заботься о своем любимце с уверенностью! 💗"""
 
@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup()
    btn = types.InlineKeyboardButton("Оплатить ПОСОБИЕ 🐾", callback_data="buy")
    markup.add(btn)
    
    if os.path.exists(COVER_PATH):
        with open(COVER_PATH, "rb") as photo:
            bot.send_photo(
                message.chat.id,
                photo,
                caption=WELCOME_TEXT,
                parse_mode="HTML",
                reply_markup=markup
            )
    else:
        bot.send_message(
            message.chat.id,
            WELCOME_TEXT,
            parse_mode="HTML",
            reply_markup=markup
        )
 
@bot.callback_query_handler(func=lambda call: call.data == "buy")
def send_invoice(call):
    prices = [types.LabeledPrice(label=TITLE, amount=PRICE_RUB * 100)]
    bot.send_invoice(
        chat_id=call.message.chat.id,
        title=TITLE,
        description=DESCRIPTION,
        invoice_payload="posobie_order",
        provider_token=PAYMENT_TOKEN,
        currency="RUB",
        prices=prices
    )
    bot.answer_callback_query(call.id)
 
@bot.pre_checkout_query_handler(func=lambda query: True)
def checkout(pre_checkout_query):
    bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)
 
@bot.message_handler(content_types=['successful_payment'])
def got_payment(message):
    # 1. Отправляем пособие покупателю
    with open(FILE_PATH, "rb") as f:
        bot.send_document(
            message.chat.id,
            f,
            caption="Оплата прошла успешно! Спасибо за покупку, вот ваш файл 🎉"
        )
    
    # 2. Отправляем уведомление вам для формирования чека в «Мой налог»
    user = message.from_user
    username = f"@{user.username}" if user.username else "без username"
    amount = message.successful_payment.total_amount / 100
    
    admin_text = (
        f"💰 <b>Новая покупка пособия!</b>\n\n"
        f"👤 Покупатель: {user.first_name} ({username})\n"
        f"🆔 ID покупателя: <code>{user.id}</code>\n"
        f"💵 Сумма: <b>{amount:.0f} ₽</b>\n\n"
        f"Не забудьте пробить чек в приложении «Мой налог» 🧾"
    )
    try:
        bot.send_message(ADMIN_ID, admin_text, parse_mode="HTML")
    except Exception as e:
        print(f"Ошибка отправки уведомления админу: {e}")
 
bot.infinity_polling()
