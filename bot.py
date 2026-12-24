import os
import telebot
from telebot import types
 
# --- ВАШИ НАСТРОЙКИ ---
TOKEN = os.environ.get('TOKEN')
PAYMENT_TOKEN = os.environ.get('PAYMENT_TOKEN')
 
TITLE = "Пособие по уходу за кошкой"
DESCRIPTION = "Полное руководство в формате PDF"
PRICE_RUB = 1000            # <--- Укажите вашу цену в рублях (целое число)
FILE_NAME = 'posobie.pdf'   # <--- Точное имя вашего файла в папке
# ----------------------
 
bot = telebot.TeleBot(TOKEN)
 
@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup()
    btn = types.InlineKeyboardButton(f"Оплатить {PRICE_RUB} ₽ 💳", callback_data="buy")
    markup.add(btn)
    bot.send_message(
        message.chat.id,
        f"Привет! Нажмите кнопку ниже, чтобы оплатить и сразу получить «{TITLE}»:",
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
