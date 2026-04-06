
import telebot
from telebot import types
import time

# 🔑 ВСТАВЬ СВОЙ ТОКЕН сюда (НО НЕ ПУБЛИКУЙ ЕГО)
TOKEN = "8210032684:AAF5tXpjpMJBxd--_WoEVpdHsac-hYpx3qQ"
bot = telebot.TeleBot(TOKEN)

# 🕹️ Данные для одного полноценного комикса
comic_pages = [
    "https://i.imgur.com/h4KZK6a.jpeg",  # страница 1
    "https://i.imgur.com/YQeSKlK.jpeg",  # страница 2
    "https://i.imgur.com/tpUSZzW.jpeg",  # страница 3
]

# Хранение прогресса пользователя
user_progress = {}

# Главное меню
def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("📖 Читать комикс"), types.KeyboardButton("ℹ️ О проекте"))
    return markup

# Кнопки для перелистывания
def page_menu(page, total):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    if page > 0:
        markup.add(types.KeyboardButton("⬅️ Предыдущая"))
    if page < total - 1:
        markup.add(types.KeyboardButton("➡️ Следующая"))
    markup.add(types.KeyboardButton("🏠 В меню"))
    return markup

# Команда /start
@bot.message_handler(commands=['start'])
def start(message):
    user_progress[message.chat.id] = 0
    bot.send_message(message.chat.id,
                     "Привет! 🤖 Я бот-библиотека комиксов!\n"
                     "Выбери, что хочешь сделать 👇",
                     reply_markup=main_menu())

# Основная логика
@bot.message_handler(content_types=['text'])
def handle_text(message):
    chat_id = message.chat.id
    text = message.text

    # Начало чтения
    if text == "📖 Читать комикс":
        user_progress[chat_id] = 0
        send_page(chat_id)

    # Следующая страница
    elif text == "➡️ Следующая":
        if chat_id in user_progress and user_progress[chat_id] < len(comic_pages) - 1:
            user_progress[chat_id] += 1
            send_page(chat_id)
        else:
            bot.send_message(chat_id, "Ты уже на последней странице 😉")

    # Предыдущая страница
    elif text == "⬅️ Предыдущая":
        if chat_id in user_progress and user_progress[chat_id] > 0:
            user_progress[chat_id] -= 1
            send_page(chat_id)
        else:
            bot.send_message(chat_id, "Это первая страница 📖")

    # Инфо о проекте
    elif text == "ℹ️ О проекте":
        bot.send_message(chat_id, "📚 Этот бот создан как проект библиотеки комиксов.\n"
                                  "Здесь можно читать комиксы прямо в Telegram! 😎")

    # Назад в меню
    elif text == "🏠 В меню":
        bot.send_message(chat_id, "Возврат в главное меню 🔙", reply_markup=main_menu())

    else:
        bot.send_message(chat_id, "Не понимаю 🤔 Выбери действие из меню 👇", reply_markup=main_menu())

# Функция отправки страницы
def send_page(chat_id):
    page = user_progress.get(chat_id, 0)
    total = len(comic_pages)
    bot.send_photo(chat_id, comic_pages[page],
                   caption=f"📖 Страница {page + 1} из {total}",
                   reply_markup=page_menu(page, total))

# Безопасный запуск (перезапуск при сбоях)
while True:
    try:
        bot.polling(non_stop=True, interval=0, timeout=20)
    except Exception as e:
        print(f"Ошибка: {e}")
        time.sleep(5)
