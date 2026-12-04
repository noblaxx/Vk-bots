from PERSONAL_DATA import VK_TOKEN, GROUP_ID
import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from vk_api.utils import get_random_id
import json
import requests
API_URL = "https://open.er-api.com/v6/latest/{}"
def send_message(peer_id, text, keyboard=None):
    params = {
        "peer_id": peer_id,
        "message": text,
        "random_id": get_random_id()
    }
    if keyboard is not None:
        params["keyboard"] = keyboard
    vk.messages.send(**params)
def get_session(peer_id):
    return sessions.setdefault(peer_id, {"state": "menu", "from": None, "to": None})
def get_currency_keyboard(action_prefix):
    kb = VkKeyboard(inline=True)
    for cur in ["RUB", "USD", "EUR"]:
        kb.add_button(cur, color=VkKeyboardColor.PRIMARY, payload={"action": action_prefix, "value": cur})
        kb.add_line()
    kb.add_button("Отмена", color=VkKeyboardColor.NEGATIVE, payload={"action": "cancel"})
    return kb.get_keyboard()
def fetch_rate(base, target):
    try:
        r = requests.get(API_URL.format(base), timeout=10)
        r.raise_for_status()
        data = r.json()
        if data.get("result") != "success" or target not in data.get("rates", {}):
            return None, "API вернул некорректные данные."
        return (data["rates"][target], data.get("time_last_update_utc", "время не указано")), None
    except Exception as e:
        return None, f"Ошибка сети: {e}"

vk_session = vk_api.VkApi(token=VK_TOKEN)
vk = vk_session.get_api()
longpoll = VkBotLongPoll(vk_session, GROUP_ID)

sessions = {}

main_kb = VkKeyboard(one_time=False)
main_kb.add_button("Начать", color=VkKeyboardColor.POSITIVE)
main_kb.add_button("Помощь", color=VkKeyboardColor.PRIMARY)
main_kb.add_line()
main_kb.add_button("Отмена", color=VkKeyboardColor.NEGATIVE)
main_kb_json = main_kb.get_keyboard()

print("Currency-bot запущен")

for event in longpoll.listen():
    if event.type == VkBotEventType.MESSAGE_NEW:
        message = event.obj.message
        
        if message.get("out", 0) != 0:
            continue
            
        text = message.get("text", "").strip()
        low_text = text.lower()
        peer_id = message["peer_id"]
        session = get_session(peer_id)

        payload_raw = message.get("payload")
        if payload_raw:
            try:
                payload = json.loads(payload_raw)
            except (json.JSONDecodeError, TypeError):
                payload = {}
            action = payload.get("action")
            value = payload.get("value")
            if action == "cancel":
                sessions[peer_id] = {"state": "menu", "from": None, "to": None}
                send_message(peer_id, "Отменено.", main_kb_json)
                continue
            if session["state"] == "choose_from" and action == "from":
                session["from"] = value
                session["state"] = "choose_to"
                send_message(peer_id, f"Исходная валюта: {value}. Выберите целевую:", get_currency_keyboard("to"))
                continue
            if session["state"] == "choose_to" and action == "to":
                session["to"] = value
                session["state"] = "wait_amount"
                send_message(peer_id, f"Целевая валюта: {value}. Введите сумму:")
                continue
        if low_text in ("начать", "start"):
            session = {"state": "choose_from", "from": None, "to": None}
            sessions[peer_id] = session
            send_message(peer_id, "Выберите исходную валюту:", get_currency_keyboard("from"))
            continue
        elif low_text == "помощь":
            send_message(peer_id, "Я конвертирую валюты (RUB, USD, EUR).\nНапиши «Начать» для выбора валют.\nИсточник курсов: open.er-api.com", main_kb_json)
            continue
        elif low_text == "отмена":
            sessions[peer_id] = {"state": "menu", "from": None, "to": None}
            send_message(peer_id, "Отменено.", main_kb_json)
            continue
        if session["state"] == "wait_amount":
            try:
                amount = float(text.replace(",", "."))
                if amount <= 0:
                    raise ValueError
            except ValueError:
                send_message(peer_id, "Введите положительное число:")
                continue
            
            if session["from"] == session["to"]:
                send_message(peer_id, f"Валюты совпадают. Сумма: {amount:g} {session['from']}", main_kb_json)
                sessions[peer_id] = {"state": "menu", "from": None, "to": None}
                continue

            result, err = fetch_rate(session["from"], session["to"])
            if err:
                send_message(peer_id, f"Не удалось получить курс: {err}", main_kb_json)
                sessions[peer_id] = {"state": "menu", "from": None, "to": None}
                continue

            rate, updated = result
            converted = amount * rate
            send_message(peer_id, f"{amount:g} {session['from']} = {converted:.2f} {session['to']}\nКурс: 1 {session['from']} = {rate:g} {session['to']}\nОбновлено: {updated}", main_kb_json)
            sessions[peer_id] = {"state": "menu", "from": None, "to": None}
            continue
            
        send_message(peer_id, "Не понимаю. Напишите «Помощь».", main_kb_json)
