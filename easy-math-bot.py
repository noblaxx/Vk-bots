from PERSONAL_DATA import VK_TOKEN, GROUP_ID
import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from vk_api.utils import get_random_id
import math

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
    return sessions.setdefault(peer_id, {"state": "menu", "a": None, "b": None, "c": None})

def solve(a, b, c):
    if a == 0:
        if b == 0:
            if c == 0:
                return "Уравнение 0 = 0 - бесконечно много решений."
            return "Уравнение не имеет решений (0 = c, c ≠ 0)."
        x = -c / b
        return f"Линейное уравнение: x = {x:g}"
    D = b * b - 4 * a * c
    if D > 0:
        x1 = (-b + math.sqrt(D)) / (2 * a)
        x2 = (-b - math.sqrt(D)) / (2 * a)
        return f"D = {D:g} > 0\nx1 = {x1:g}\nx2 = {x2:g}"
    elif D == 0:
        x = -b / (2 * a)
        return f"D = 0\nx = {x:g}"
    else:
        return f"D = {D:g} < 0 - действительных корней нет."

vk_session = vk_api.VkApi(token=VK_TOKEN)
vk = vk_session.get_api()
longpoll = VkBotLongPoll(vk_session, GROUP_ID)

sessions = {}

keyboard = VkKeyboard(one_time=False)
keyboard.add_button("Уравнение", color=VkKeyboardColor.PRIMARY)
keyboard.add_button("Помощь", color=VkKeyboardColor.SECONDARY)
keyboard.add_line()
keyboard.add_button("Отмена", color=VkKeyboardColor.NEGATIVE)
kb_json = keyboard.get_keyboard()

print("Math-bot запущен")

for event in longpoll.listen():
    if event.type == VkBotEventType.MESSAGE_NEW:
        message = event.obj.message
        
        if message.get("out", 0) != 0:
            continue
            
        text = message.get("text", "").strip()
        peer_id = message["peer_id"]
        session = get_session(peer_id)
        low_text = text.lower()

        if low_text in ("начать", "start"):
            sessions[peer_id] = {"state": "menu", "a": None, "b": None, "c": None}
            send_message(peer_id, "Привет! Я решаю квадратные уравнения.\nНапиши «Уравнение» для старта или «Помощь».", kb_json)
            continue
        elif low_text == "помощь":
            send_message(peer_id, "Я решаю уравнения a*x² + b*x + c = 0.\nНапишите «Уравнение», затем введите a, b, c по очереди.\n«Отмена» — вернуться в меню.", kb_json)
            continue
        elif low_text == "отмена":
            sessions[peer_id] = {"state": "menu", "a": None, "b": None, "c": None}
            send_message(peer_id, "Действие отменено. Вы в главном меню.", kb_json)
            continue

        if session["state"] == "menu":
            if low_text == "уравнение":
                session["state"] = "wait_a"
                send_message(peer_id, "Введите коэффициент a:")
            else:
                send_message(peer_id, "Не понимаю. Напиши «Помощь» или «Уравнение».", kb_json)
        
        elif session["state"] == "wait_a":
            try:
                session["a"] = float(text.replace(",", "."))
                session["state"] = "wait_b"
                send_message(peer_id, "Введите коэффициент b:")
            except ValueError:
                send_message(peer_id, "Ошибка: a должно быть числом. Попробуйте снова:")
                
        elif session["state"] == "wait_b":
            try:
                session["b"] = float(text.replace(",", "."))
                session["state"] = "wait_c"
                send_message(peer_id, "Введите коэффициент c:")
            except ValueError:
                send_message(peer_id, "Ошибка: b должно быть числом. Попробуйте снова:")
                
        elif session["state"] == "wait_c":
            try:
                session["c"] = float(text.replace(",", "."))
                result = solve(session["a"], session["b"], session["c"])
                session["state"] = "menu"
                send_message(peer_id, result, kb_json)
            except ValueError:
                send_message(peer_id, "Ошибка: c должно быть числом. Попробуйте снова:")
