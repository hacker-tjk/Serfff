# main.py
import os
import io
import json
import logging
import asyncio
import requests
import base64
from datetime import datetime
from typing import Optional, Dict, Any
import g4f
from g4f.Provider import (
    RetryProvider,
    AsyncGeneratorProvider,
    Chatgpt4Online,
    ChatgptDemo,
    ChatgptFree,
    GptGo,
    You,
    Bing,
    DeepInfra,
    HuggingChat
)
import telebot
from telebot import types
from PIL import Image
import numpy as np
import cv2

# 
TELEGRAM_TOKEN = "8530652164:AAGW7kZnCWc8UuoHaKUIHI5lW9rNg5_37l4"
HUGGINGFACE_API_KEY = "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"
SECURITYTRAILS_API_KEY = "Ku73NUcmbfIo_GprOEAHbrvhgZKYxYGF"

#  
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

#  
bot = telebot.TeleBot(TELEGRAM_TOKEN)

#  G4F
g4f.debug.logging = True
g4f.debug.version_check = False

#   G4F
PROVIDERS = [
    Chatgpt4Online,
    ChatgptDemo,
    ChatgptFree,
    GptGo,
    You,
    Bing,
    DeepInfra,
    HuggingChat
]

#   
user_sessions = {}
user_settings = {}

#     
CREATOR_INFO = {
    "name": "AI IMAGE HD",
    "description": "      ",
    "mission": "    ",
    "version": "2.0.0",
    "creator": " AI Developers",
    "features": [
        "   ",
        "   ",
        "    ",
        "  ",
        " "
    ]
}

def get_user_settings(user_id: int) -> Dict[str, Any]:
    """  """
    if user_id not in user_settings:
        user_settings[user_id] = {
            "provider": "Chatgpt4Online",
            "model": "gpt-4",
            "image_size": "1024x1024",
            "video_duration": 5,
            "language": "ru"
        }
    return user_settings[user_id]

def update_user_settings(user_id: int, settings: Dict[str, Any]) -> None:
    """  """
    if user_id not in user_settings:
        user_settings[user_id] = {}
    user_settings[user_id].update(settings)

def get_provider_by_name(provider_name: str):
    """   """
    provider_map = {
        "Chatgpt4Online": Chatgpt4Online,
        "ChatgptDemo": ChatgptDemo,
        "ChatgptFree": ChatgptFree,
        "GptGo": GptGo,
        "You": You,
        "Bing": Bing,
        "DeepInfra": DeepInfra,
        "HuggingChat": HuggingChat
    }
    return provider_map.get(provider_name, Chatgpt4Online)

def create_main_menu():
    """  """
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    buttons = [
        types.KeyboardButton("   "),
        types.KeyboardButton("  "),
        types.KeyboardButton("  "),
        types.KeyboardButton(" "),
        types.KeyboardButton("  "),
        types.KeyboardButton(" "),
        types.KeyboardButton(" API "),
        types.KeyboardButton(" SecurityTrails")
    ]
    markup.add(*buttons)
    return markup

def create_settings_menu():
    """  """
    markup = types.InlineKeyboardMarkup(row_width=2)
    buttons = [
        types.InlineKeyboardButton(" ", callback_data="settings_provider"),
        types.InlineKeyboardButton("  ", callback_data="settings_image_size"),
        types.InlineKeyboardButton("  ", callback_data="settings_video_duration"),
        types.InlineKeyboardButton(" ", callback_data="settings_language"),
        types.InlineKeyboardButton(" ", callback_data="main_menu")
    ]
    markup.add(*buttons)
    return markup

def create_provider_menu():
    """   """
    markup = types.InlineKeyboardMarkup(row_width=2)
    providers = [
        ("Chatgpt4Online", "provider_Chatgpt4Online"),
        ("ChatgptDemo", "provider_ChatgptDemo"),
        ("ChatgptFree", "provider_ChatgptFree"),
        ("GptGo", "provider_GptGo"),
        ("You", "provider_You"),
        ("Bing", "provider_Bing"),
        ("DeepInfra", "provider_DeepInfra"),
        ("HuggingChat", "provider_HuggingChat")
    ]
    buttons = [types.InlineKeyboardButton(name, callback_data=callback) for name, callback in providers]
    buttons.append(types.InlineKeyboardButton(" ", callback_data="settings"))
    markup.add(*buttons)
    return markup

def create_image_size_menu():
    """    """
    markup = types.InlineKeyboardMarkup(row_width=2)
    sizes = [
        ("512x512", "size_512x512"),
        ("768x768", "size_768x768"),
        ("1024x1024", "size_1024x1024")
    ]
    buttons = [types.InlineKeyboardButton(name, callback_data=callback) for name, callback in sizes]
    buttons.append(types.InlineKeyboardButton(" ", callback_data="settings"))
    markup.add(*buttons)
    return markup

def create_video_duration_menu():
    """    """
    markup = types.InlineKeyboardMarkup(row_width=3)
    durations = [
        ("3 ", "duration_3"),
        ("5 ", "duration_5"),
        ("10 ", "duration_10")
    ]
    buttons = [types.InlineKeyboardButton(name, callback_data=callback) for name, callback in durations]
    buttons.append(types.InlineKeyboardButton(" ", callback_data="settings"))
    markup.add(*buttons)
    return markup

def create_language_menu():
    """   """
    markup = types.InlineKeyboardMarkup(row_width=2)
    languages = [
        ("", "lang_ru"),
        ("English", "lang_en"),
        ("", "lang_zh")
    ]
    buttons = [types.InlineKeyboardButton(name, callback_data=callback) for name, callback in languages]
    buttons.append(types.InlineKeyboardButton(" ", callback_data="settings"))
    markup.add(*buttons)
    return markup

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    """  /start"""
    logger.info(f"User {message.from_user.id} started bot")
    welcome_text = f"""
    {CREATOR_INFO['name']}!

   -  :
    
    
     
   

    :
"""
    bot.reply_to(message, welcome_text, reply_markup=create_main_menu())

@bot.message_handler(func=lambda message: message.text == "   ")
def chat_mode(message):
    """   """
    user_id = message.from_user.id
    user_sessions[user_id] = {"mode": "chat", "context": []}
    bot.reply_to(message, "   .   :")

@bot.message_handler(func=lambda message: message.text == "  ")
def image_mode(message):
    """  """
    user_id = message.from_user.id
    user_sessions[user_id] = {"mode": "image"}
    bot.reply_to(message, "   ,   :")

@bot.message_handler(func=lambda message: message.text == "  ")
def video_mode(message):
    """  """
    user_id = message.from_user.id
    user_sessions[user_id] = {"mode": "video"}
    bot.reply_to(message, "      :")

@bot.message_handler(func=lambda message: message.text == " ")
def settings_menu(message):
    """ """
    user_id = message.from_user.id
    settings = get_user_settings(user_id)
    settings_text = f"""
 :

 : {settings['provider']}
  : {settings['image_size']}
  : {settings['video_duration']} 
 : {settings['language']}
"""
    bot.reply_to(message, settings_text, reply_markup=create_settings_menu())

@bot.message_handler(func=lambda message: message.text == "  ")
def about_project(message):
    """  """
    about_text = f"""
   {CREATOR_INFO['name']}:

 : {CREATOR_INFO['name']}
 : {CREATOR_INFO['mission']}
 : {CREATOR_INFO['creator']}
 : {CREATOR_INFO['version']}

  :
"""
    for i, feature in enumerate(CREATOR_INFO['features'], 1):
        about_text += f"{i}. {feature}\n"
    
    bot.reply_to(message, about_text, reply_markup=create_main_menu())

@bot.message_handler(func=lambda message: message.text == " ")
def show_statistics(message):
    """ """
    stats_text = f"""
 :

 : {len(user_settings)}
  : {len(user_sessions)}
  : 24/7
  G4F: 0.5.7.3
"""
    bot.reply_to(message, stats_text, reply_markup=create_main_menu())

@bot.message_handler(func=lambda message: message.text == " API ")
def show_api_keys(message):
    """ API  ( )"""
    keys_text = """
  API :

 HuggingFace: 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
 SecurityTrails: Ku73NUcmbfIo_GprOEAHbrvhgZKYxYGF

 : API      
"""
    bot.reply_to(message, keys_text, reply_markup=create_main_menu())

@bot.message_handler(func=lambda message: message.text == " SecurityTrails")
def securitytrails_info(message):
    """  SecurityTrails"""
    info_text = """
 SecurityTrails API:

 API Key: Ku73NUcmbfIo_GprOEAHbrvhgZKYxYGF
 Credentials URL: https://securitytrails.com/app/account/credentials

 :
 WHOIS lookup
 DNS history
 Subdomain enumeration
 IP geolocation
 SSL certificate data
"""
    bot.reply_to(message, info_text, reply_markup=create_main_menu())

@bot.callback_query_handler(func=lambda call: call.data == "main_menu")
def main_menu_callback(call):
    """    """
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=" :",
        reply_markup=create_main_menu()
    )

@bot.callback_query_handler(func=lambda call: call.data == "settings")
def settings_callback(call):
    """ """
    user_id = call.from_user.id
    settings = get_user_settings(user_id)
    settings_text = f"""
 :

 : {settings['provider']}
  : {settings['image_size']}
  : {settings['video_duration']} 
 : {settings['language']}
"""
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=settings_text,
        reply_markup=create_settings_menu()
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith("settings_"))
def settings_options_callback(call):
    """  """
    option = call.data.split("_")[1]
    
    if option == "provider":
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=" :",
            reply_markup=create_provider_menu()
        )
    elif option == "image_size":
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="  :",
            reply_markup=create_image_size_menu()
        )
    elif option == "video_duration":
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="  :",
            reply_markup=create_video_duration_menu()
        )
    elif option == "language":
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=" :",
            reply_markup=create_language_menu()
        )

@bot.callback_query_handler(func=lambda call: call.data.startswith("provider_"))
def provider_callback(call):
    """  """
    user_id = call.from_user.id
    provider_name = call.data.split("_")[1]
    update_user_settings(user_id, {"provider": provider_name})
    bot.answer_callback_query(call.id, f" : {provider_name}")
    settings = get_user_settings(user_id)
    settings_text = f"""
  :

 : {settings['provider']}
  : {settings['image_size']}
  : {settings['video_duration']} 
 : {settings['language']}
"""
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=settings_text,
        reply_markup=create_settings_menu()
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith("size_"))
def image_size_callback(call):
    """   """
    user_id = call.from_user.id
    size = call.data.split("_")[1]
    update_user_settings(user_id, {"image_size": size})
    bot.answer_callback_query(call.id, f"  : {size}")
    settings = get_user_settings(user_id)
    settings_text = f"""
  :

 : {settings['provider']}
  : {settings['image_size']}
  : {settings['video_duration']} 
 : {settings['language']}
"""
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=settings_text,
        reply_markup=create_settings_menu()
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith("duration_"))
def video_duration_callback(call):
    """   """
    user_id = call.from_user.id
    duration = int(call.data.split("_")[1])
    update_user_settings(user_id, {"video_duration": duration})
    bot.answer_callback_query(call.id, f"  : {duration} ")
    settings = get_user_settings(user_id)
    settings_text = f"""
  :

 : {settings['provider']}
  : {settings['image_size']}
  : {settings['video_duration']} 
 : {settings['language']}
"""
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=settings_text,
        reply_markup=create_settings_menu()
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith("lang_"))
def language_callback(call):
    """  """
    user_id = call.from_user.id
    lang = call.data.split("_")[1]
    update_user_settings(user_id, {"language": lang})
    bot.answer_callback_query(call.id, f" : {lang}")
    settings = get_user_settings(user_id)
    settings_text = f"""
  :

 : {settings['provider']}
  : {settings['image_size']}
  : {settings['video_duration']} 
 : {settings['language']}
"""
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=settings_text,
        reply_markup=create_settings_menu()
    )

def generate_text_response(prompt: str, user_id: int) -> str:
    """    G4F"""
    try:
        settings = get_user_settings(user_id)
        provider = get_provider_by_name(settings['provider'])
        
        response = g4f.ChatCompletion.create(
            model=g4f.models.gpt_4,
            provider=provider,
            messages=[{"role": "user", "content": prompt}],
            stream=False
        )
        
        if isinstance(response, str):
            return response
        elif hasattr(response, '__iter__'):
            return ''.join([chunk for chunk in response])
        else:
            return str(response)
            
    except Exception as e:
        logger.error(f"Error in text generation: {e}")
        return ",     .  ."

def generate_image(prompt: str, user_id: int) -> Optional[bytes]:
    """   HuggingFace"""
    try:
        settings = get_user_settings(user_id)
        size = settings['image_size']
        
        #   Stable Diffusion
        API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-2-1"
        headers = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"}
        
        payload = {
            "inputs": prompt,
            "parameters": {
                "height": int(size.split('x')[0]),
                "width": int(size.split('x')[1])
            }
        }
        
        response = requests.post(API_URL, headers=headers, json=payload)
        
        if response.status_code == 200:
            return response.content
        else:
            logger.error(f"Image generation failed: {response.text}")
            return None
            
    except Exception as e:
        logger.error(f"Error in image generation: {e}")
        return None

def generate_hugging_face_image(prompt: str) -> Optional[bytes]:
    """   HuggingFace API"""
    try:
        API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-2-1"
        headers = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"}
        
        payload = {"inputs": prompt}
        response = requests.post(API_URL, headers=headers, json=payload)
        
        if response.status_code == 200:
            return response.content
        else:
            logger.error(f"HuggingFace API error: {response.text}")
            return None
            
    except Exception as e:
        logger.error(f"Error in HuggingFace image generation: {e}")
        return None

def create_video_with_face(prompt: str, duration: int) -> Optional[bytes]:
    """    """
    try:
        #      
        width, height = 640, 480
        fps = 30
        total_frames = duration * fps
        
        #     
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        temp_filename = f"temp_video_{datetime.now().timestamp()}.mp4"
        
        out = cv2.VideoWriter(temp_filename, fourcc, fps, (width, height))
        
        #    
        for i in range(total_frames):
            #   
            frame = np.zeros((height, width, 3), dtype=np.uint8)
            
            #   
            center_x, center_y = width // 2, height // 2
            
            #  ()
            cv2.circle(frame, (center_x, center_y), 100, (255, 255, 255), -1)
            
            # 
            eye_offset = 30
            cv2.circle(frame, (center_x - eye_offset, center_y - 20), 15, (0, 0, 0), -1)
            cv2.circle(frame, (center_x + eye_offset, center_y - 20), 15, (0, 0, 0), -1)
            
            #  ( )
            mouth_width = 80 + int(20 * np.sin(i * 0.1))  #   
            cv2.ellipse(frame, (center_x, center_y + 40), (mouth_width, 20), 0, 0, 180, (0, 0, 0), 3)
            
            #  
            cv2.putText(frame, "AI IMAGE HD", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.putText(frame, prompt[:30], (10, height - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1)
            
            out.write(frame)
        
        out.release()
        
        #    
        with open(temp_filename, 'rb') as f:
            video_bytes = f.read()
        
        #   
        os.remove(temp_filename)
        
        return video_bytes
        
    except Exception as e:
        logger.error(f"Error in video generation: {e}")
        return None

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    """   """
    user_id = message.from_user.id
    text = message.text
    
    if user_id in user_sessions:
        session = user_sessions[user_id]
        
        if session["mode"] == "chat":
            #   
            bot.reply_to(message, "  ...")
            response = generate_text_response(text, user_id)
            bot.reply_to(message, response, reply_markup=create_main_menu())
            
        elif session["mode"] == "image":
            #  
            bot.reply_to(message, "  ...")
            image_bytes = generate_hugging_face_image(text)
            
            if image_bytes:
                bot.send_photo(message.chat.id, image_bytes, caption=f" {text}")
                bot.reply_to(message, "  !", reply_markup=create_main_menu())
            else:
                bot.reply_to(message, "    ", reply_markup=create_main_menu())
                
        elif session["mode"] == "video":
            #  
            bot.reply_to(message, "     ...")
            settings = get_user_settings(user_id)
            duration = settings['video_duration']
            video_bytes = create_video_with_face(text, duration)
            
            if video_bytes:
                bot.send_video(message.chat.id, video_bytes, caption=f" {text}")
                bot.reply_to(message, "  !", reply_markup=create_main_menu())
            else:
                bot.reply_to(message, "    ", reply_markup=create_main_menu())
                
        #  
        del user_sessions[user_id]
        
    else:
        #    ,   
        bot.reply_to(message, ",    :", reply_markup=create_main_menu())

def securitytrails_lookup(domain: str) -> Dict[str, Any]:
    """   SecurityTrails API"""
    try:
        url = f"https://api.securitytrails.com/v1/domain/{domain}"
        headers = {"APIKEY": SECURITYTRAILS_API_KEY}
        
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"API request failed: {response.status_code}"}
    except Exception as e:
        return {"error": str(e)}

def main():
    """   """
    logger.info("Starting AI IMAGE HD Telegram Bot...")
    logger.info(f"Bot username: @{bot.get_me().username}")
    logger.info("G4F version: 0.5.7.3")
    logger.info("Features: Text generation, Image creation, Video generation")
    
    #  
    try:
        bot.infinity_polling(timeout=60, long_polling_timeout=120)
    except Exception as e:
        logger.error(f"Bot polling error: {e}")
        #    5 
        asyncio.sleep(5)
        main()

if __name__ == "__main__":
    main()