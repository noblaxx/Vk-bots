from PERSONAL_DATA import VK_TOKEN, GROUP_ID
import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from vk_api.utils import get_random_id

def send_message(peer_id, text, keyboard=None):
    params = {
        "peer_id": peer_id,
        "message": text,
        "random_id": get_random_id()
    }
    if keyboard is not None:
        params["keyboard"] = keyboard
    vk.messages.send(**params)

def get_answer(text):
    text = text.lower().strip()
    if text == "привет":
        return "Привет! Рад тебя видеть"
    elif text == "пока":
        return "Пока! До скорых встреч!"
    elif text == "помощь":
        return "Доступные команды:\n• Привет\n• Пока\n• Помощь"
    else:
        return "Неизвестная команда. Напиши: помощь"

vk_session = vk_api.VkApi(token=VK_TOKEN)
vk = vk_session.get_api()
longpoll = VkBotLongPoll(vk_session, GROUP_ID)
keyboard = VkKeyboard(one_time=False)
keyboard.add_button("Привет", color=VkKeyboardColor.PRIMARY)
keyboard.add_button("Пока", color=VkKeyboardColor.SECONDARY)
keyboard.add_line()
keyboard.add_button("Помощь", color=VkKeyboardColor.POSITIVE)
kb_json = keyboard.get_keyboard()

print("Hello-bot запущен")

for event in longpoll.listen():
    if event.type == VkBotEventType.MESSAGE_NEW:
        message = event.obj.message
        
        if message.get("out", 0) != 0:
            continue
            
        text = message.get("text", "")
        peer_id = message["peer_id"]
        
        answer = get_answer(text)
        send_message(peer_id, answer, kb_json)
