from PERSONAL_DATA import VK_TOKEN, GROUP_ID
import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.utils import get_random_id

def send_message(peer_id, text):
    vk.messages.send(
        peer_id=peer_id,
        message=text,
        random_id=get_random_id()
    )

vk_session = vk_api.VkApi(token=VK_TOKEN)
vk = vk_session.get_api()
longpoll = VkBotLongPoll(vk_session, GROUP_ID)

print("Echo-bot запущен")

for event in longpoll.listen():
    if event.type == VkBotEventType.MESSAGE_NEW:
        message = event.obj.message
        if message.get("out", 0) != 0:
            continue
            
        text = message.get("text", "").strip()
        peer_id = message["peer_id"]
        
        print(f"peer_id: {peer_id}, текст: '{text}'")
        
        if not text:
            send_message(peer_id, "Вы отправили пустое сообщение. Напишите что-нибудь!")
        else:
            send_message(peer_id, f"Эхо: {text}")
