import os
import telebot
from telebot import types
 
# --- ВАШИ НАСТРОЙКИ ---
TOKEN = os.environ.get('TOKEN')
PAYMENT_TOKEN = os.environ.get('PAYMENT_TOKEN')
 
TITLE = "Полное пособие по уходу за домашней кошкой"
DESCRIPTION = "Большой PDF-гид + чек-лист и видео-бонус. Файл придёт сразу после оплаты."
PRICE_RUB = 1000              # Цена в рублях
COVER_NAME = 'CA1BAEB9-498E-4528-9EB2-7764CCF17D2C.png'      # Точное имя файла картинки-обложки
FILE_NAME = 'posobie.pdf'     # Точное имя PDF-файла пособия
# ----------------------
 
bot = telebot.TeleBot(TOKEN)
 
WELCOME_TEXT = """🐾 Хочешь, чтобы твоя кошка была здоровой, ухоженной и счастливой, а ты знал(а), как правильно о ней заботиться? 💗
 
Я подготовила для тебя «Полное пособие по уходу за домашней кошкой» — большой гид, в котором собрала всё самое важное для заботливых хозяев! 🐱
 
Внутри ты узнаешь:
💕 Как выбрать кошку и подготовить дом к её появлению.
💕 Как правильно кормить питомца, выбирать корм и какие продукты опасны.
💕 Как ухаживать за шерстью, стричь когти, чистить уши, глаза и зубы.
💕 Как защитить кошку от паразитов, какие прививки нужны и на какие симптомы обращать внимание.
💕 Как понимать поведение и психологию кошки.
💕 Ответы на частые вопросы и разбор популярных мифов.
 
🎁 Бонусы внутри:
— Чек-лист полезных товаров для кошки на Wildberries.
— Видео о том, как правильно стричь когти.
 
Больше не придётся искать информацию по десяткам разных источников — самое важное собрано в одном месте! 💗
 
<b>1 000 ₽</b> вместо <s>2 500 ₽</s>
 
Забирай пособие и заботься о своём пушистом любимце с уверенностью! 
 
Пособие основано на личном опыте автора и не заменяет консультацию ветеринарного врача."""
 
@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup()
    btn = types.InlineKeyboardButton("Оплатить ПОСОБИЕ 🐾", callback_data="buy")
    markup.add(btn)
    
    if os.path.exists(COVER_NAME):
        with open(COVER_NAME, "rb") as photo:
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
    with open(FILE_NAME, "rb") as f:
        bot.send_document(message.chat.id, f, caption="Оплата прошла успешно! Спасибо за покупку, вот ваш файл 🎉")
 
bot.infinity_polling()
