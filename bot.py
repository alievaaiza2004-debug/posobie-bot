import os
import time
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
 
DOCS_FILES = ['oferta.pdf', 'politika.pdf', 'soglasie.pdf']
USERS_FILE = 'users.txt'
 
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
COVER_PATH = os.path.join(BASE_DIR, COVER_NAME)
FILE_PATH = os.path.join(BASE_DIR, FILE_NAME)
USERS_PATH = os.path.join(BASE_DIR, USERS_FILE)
 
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
 
def get_users():
    if not os.path.exists(USERS_PATH):
        return set()
    with open(USERS_PATH, "r", encoding="utf-8") as f:
        return {line.strip() for line in f if line.strip()}
 
def save_user(user_id):
    users = get_users()
    if str(user_id) not in users:
        with open(USERS_PATH, "a", encoding="utf-8") as f:
            f.write(f"{user_id}\n")
 
def remove_user(user_id):
    users = get_users()
    if str(user_id) in users:
        users.remove(str(user_id))
        with open(USERS_PATH, "w", encoding="utf-8") as f:
            for uid in users:
                f.write(f"{uid}\n")
 
@bot.message_handler(commands=['start'])
def start(message):
    save_user(message.from_user.id)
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
 
@bot.message_handler(commands=['users'])
def count_users(message):
    if message.from_user.id != ADMIN_ID:
        return
    users = get_users()
    bot.send_message(ADMIN_ID, f"👥 В базе на рассылку (ещё не оплатили): <b>{len(users)} чел.</b>", parse_mode="HTML")
 
@bot.message_handler(commands=['send'])
def broadcast(message):
    if message.from_user.id != ADMIN_ID:
        return
 
    text = message.text.replace('/send', '', 1).strip()
    if not text:
        bot.send_message(
            ADMIN_ID,
            "Напишите текст после команды, например:\n`/send Напоминаем, цена 1500 ₽ действует до 10 января!`",
            parse_mode="Markdown"
        )
        return
 
    users = get_users()
    sent, blocked = 0, 0
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Оплатить ПОСОБИЕ 🐾", callback_data="buy"))
 
    for uid in users:
        try:
            bot.send_message(int(uid), text, parse_mode="HTML", reply_markup=markup)
            sent += 1
            time.sleep(0.05)
        except Exception:
            blocked += 1
 
    bot.send_message(ADMIN_ID, f"📢 Рассылка завершена!\n✅ Доставлено: {sent}\n🚫 Заблокировали бота: {blocked}")
 
@bot.message_handler(func=lambda m: m.text and m.text.strip().lower() in ['стоп', 'stop', 'отписаться'])
def unsubscribe(message):
    remove_user(message.from_user.id)
    bot.send_message(message.chat.id, "Вы успешно отписались от рассылки. Если захотите вернуться, просто нажмите /start.")
 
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
    # Исключаем купившего из базы рассылки по неоплатившим
    remove_user(message.from_user.id)
 
    bot.send_message(
        message.chat.id,
        "✅ Оплата прошла! Загружаю пособие, это займёт 20–30 секунд..."
    )
 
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
