import os
import telebot
from telebot import types

# --- ВАШИ НАСТРОЙКИ ---
TOKEN = os.environ.get('TOKEN')
PAYMENT_TOKEN = os.environ.get('PAYMENT_TOKEN')
ADMIN_ID = os.environ.get('ADMIN_ID')  # Опционально: ваш Telegram ID для уведомлений

TITLE = "Полное пособие по уходу за кошкой"
DESCRIPTION = "Большой PDF-гид + чек-лист и видео-бонус. Файл придёт сразу после оплаты."
PRICE_RUB = 1500              # Исправлено: убран пробел
COVER_NAME = 'cover.jpg'      # Имя картинки на GitHub
FILE_NAME = 'posobie.pdf'     # Имя PDF-файла на GitHub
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
 
<b>1 500 ₽</b> вместо <s>3 000 ₽</s>
 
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
    if os.path.exists(FILE_PATH):
        with open(FILE_PATH, "rb") as f:
            bot.send_document(
                message.chat.id,
                f,
                caption="Оплата прошла успешно! Спасибо за покупку, вот ваш файл 🎉"
            )
    else:
        bot.send_message(
            message.chat.id,
            "Оплата прошла успешно! Но файл временно недоступен — напишите автору, и вам отправят его вручную."
        )
        
    if ADMIN_ID:
        user = message.from_user
        bot.send_message(
            ADMIN_ID,
            f"💰 Новая оплата {PRICE_RUB} ₽ от @{user.username or user.first_name} (ID: {user.id})"
        )

bot.infinity_polling()
