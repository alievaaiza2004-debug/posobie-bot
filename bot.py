import os
import telebot
from telebot import types

TOKEN = os.environ.get('TOKEN')
PAYMENT_TOKEN = os.environ.get('PAYMENT_TOKEN')
ADMIN_ID = 5382222253

TITLE = "Полное пособие по уходу за кошкой"
DESCRIPTION = "Большой PDF-гид + чек-лист и видео-бонус. Файл придёт сразу после оплаты."
PRICE_RUB = 1500
COVER_NAME = 'cover.jpg'
FILE_NAME = 'posobie.pdf'

# Имена файлов с документами (загрузите их в папку с ботом на GitHub)
DOCS_FILES = ['oferta.pdf', 'politika.pdf', 'soglasie.pdf']
BUYERS_FILE = 'buyers.txt'

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
COVER_PATH = os.path.join(BASE_DIR, COVER_NAME)
FILE_PATH = os.path.join(BASE_DIR, FILE_NAME)
BUYERS_PATH = os.path.join(BASE_DIR, BUYERS_FILE)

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

Забирай пособие и заботься о своем любимце с уверенностью! 💗

<i>Нажимая кнопку оплаты, вы принимаете условия Договора оферты и даёте Согласие на обработку персональных данных (/docs).</i>"""

def save_buyer(user_id):
    existing = set()
    if os.path.exists(BUYERS_PATH):
        with open(BUYERS_PATH, "r", encoding="utf-8") as f:
            existing = {line.strip() for line in f if line.strip()}
    if str(user_id) not in existing:
        with open(BUYERS_PATH, "a", encoding="utf-8") as f:
            f.write(f"{user_id}\n")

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

@bot.message_handler(commands=['docs'])
def send_docs(message):
    bot.send_message(message.chat.id, "📄 Отправляю правовые документы для ознакомления:")
    for doc_name in DOCS_FILES:
        doc_path = os.path.join(BASE_DIR, doc_name)
        if os.path.exists(doc_path):
            with open(doc_path, "rb") as doc:
                bot.send_document(message.chat.id, doc)
        else:
            print(f"Файл документа не найден: {doc_path}")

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
    # 1. Мгновенное подтверждение оплаты
    bot.send_message(
        message.chat.id,
        "✅ Оплата прошла! Загружаю пособие, это займёт 20–30 секунд..."
    )

    # 2. Сохраняем ID покупателя для рассылок
    save_buyer(message.from_user.id)

    # 3. Отправляем пособие покупателю
    if os.path.exists(FILE_PATH):
        with open(FILE_PATH, "rb") as f:
            bot.send_document(
                message.chat.id,
                f,
                caption="Спасибо за покупку, вот ваш файл 🎉"
            )
    else:
        bot.send_message(
            message.chat.id,
            "Файл временно недоступен на сервере — напишите автору, и вам сразу отправят его вручную."
        )

    # 4. Отправляем уведомление о покупке админу
    user = message.from_user
    username = f"@{user.username}" if user.username else "без username"
    amount = message.successful_payment.total_amount / 100

    admin_text = (
        f"💰 <b>Новая покупка пособия!</b>\n\n"
        f"👤 Покупатель: {user.first_name} ({username})\n"
        f"🆔 ID покупателя: <code>{user.id}</code>\n"
        f"💵 Сумма: <b>{amount:.0f} ₽</b>"
    )
    try:
        bot.send_message(ADMIN_ID, admin_text, parse_mode="HTML")
    except Exception as e:
        print(f"Ошибка отправки уведомления админу: {e}")

bot.infinity_polling()
