import requests
from django.conf import settings

def send_telegram_message(chat_id, text):
    """Принимает chat_id и сообщение, и отправляет сообщение пользователю в ТГ"""
    url = f'https://api.telegram.org/bot{settings.TG_TOKEN}/sendMessage'
    params = {'chat_id': chat_id, 'text': text}
    response = requests.post(url, params=params, timeout=10)
    if not response.ok:
        raise RuntimeError(
            f"Telegram вернул {response.status_code}: {response.json().get('description')}"
        )


def get_tg_chat_id():
    url = f"https://api.telegram.org/bot{settings.TG_TOKEN}/getUpdates"
    response = requests.get(url, timeout=10)
    for update in response.json()["result"]:
        message = update.get("message", {})
        if message.get("text") == "Проверка":
            print("Твой CHAT_ID:", message["chat"]["id"])
            return message["chat"]["id"]