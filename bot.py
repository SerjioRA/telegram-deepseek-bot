import os
import telebot
from openai import OpenAI
import time

# Получаем ключи из переменных окружения
BOT_TOKEN = os.environ.get('BOT_TOKEN')
DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY')

if not BOT_TOKEN or not DEEPSEEK_API_KEY:
    raise ValueError("Отсутствуют переменные окружения BOT_TOKEN или DEEPSEEK_API_KEY")

bot = telebot.TeleBot(BOT_TOKEN)

# Подключаемся к DeepSeek
client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com/v1"   # обязательно!
)

# История диалога (для одного пользователя; для нескольких нужно хранить по chat_id)
conversation_history = []

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "Привет! Я бот с DeepSeek. Задай вопрос!")

@bot.message_handler(commands=['help'])
def help_cmd(message):
    bot.reply_to(message, "/start - начало\n/clear - очистить историю")

@bot.message_handler(commands=['clear'])
def clear(message):
    global conversation_history
    conversation_history = []
    bot.reply_to(message, "История очищена.")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    global conversation_history
    user_input = message.text
    conversation_history.append({"role": "user", "content": user_input})

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",          # или "deepseek-coder" для программирования
            messages=conversation_history,
            max_tokens=500
        )
        ai_text = response.choices[0].message.content
        bot.reply_to(message, ai_text)
        conversation_history.append({"role": "assistant", "content": ai_text})
    except Exception as e:
        print(f"Ошибка при обращении к DeepSeek: {e}")
        bot.reply_to(message, "Ошибка при обращении к DeepSeek. Проверьте ключ и баланс.")

if __name__ == '__main__':
    print("Бот запущен...")
    # Бесконечный polling с перезапуском при ошибках
    while True:
        try:
            bot.polling(none_stop=True, interval=0, timeout=20)
        except Exception as e:
            print(f"Ошибка соединения: {e}. Перезапуск через 5 секунд...")
            time.sleep(5)