import os
import telebot
from telebot import types
from geopy.distance import geodesic
# from flask import Flask, request  # <-- Webhook uchun kerak

# ... ATMS va funksiyalar (main_menu, location_menu, start_message, menu_handler) o'zgarmaydi ...

# --- Lokatsiyani qabul qilish ---
@bot.message_handler(content_types=['location'])
def handle_location(message):
    if not message.location:
        bot.send_message(message.chat.id, "Iltimos, lokatsiya yuboring 📍", reply_markup=location_menu())
        return

    user_loc = (message.location.latitude, message.location.longitude)
    results = []
    for atm in ATMS:
        distance_km = geodesic(user_loc, atm["location"]).km
        results.append((atm["name"], distance_km, atm["location"]))

    results.sort(key=lambda x: x[1])
    nearest = results[:3]

    reply = "🏧 Eng yaqin bankomatlar:\n\n"
    
    # Eng yaqin 3 ta ATMni alohida xabar sifatida yuborish
    for name, dist, loc in nearest:
        # Xaritaga to'g'ri yo'naltirish uchun
        google_maps_link = f"https://www.google.com/maps/search/?api=1&query={loc[0]},{loc[1]}"
        
        # Lokatsiyani xabar bilan birga yuborish (eng yaxshi usul)
        bot.send_location(
            message.chat.id, 
            latitude=loc[0], 
            longitude=loc[1], 
            reply_markup=main_menu(),
            caption=f"🏦 {name}\n📏 {dist:.2f} km\n[🌍 Xaritada ochish]({google_maps_link})",
            parse_mode="Markdown"
        )
        
    # Asosiy menyuni qaytarish
    if not nearest:
        bot.send_message(message.chat.id, "Afsuski, yaqin atrofda ATM topilmadi.", reply_markup=main_menu())


# --- PythonAnywhere Webhook uchun kod (bot.py faylida bo'lishi kerak emas!) ---
# PythonAnywhere Veb Ilova (Web App) sozlamalari faylida (masalan, wsgi.py) quyidagilar bo'ladi:
"""
from flask import Flask, request

# Faylingizni import qilamiz
from your_bot_file_name import bot

# ... flask sozlamalari va webhookni ishga tushirish kodi bu yerda yoziladi
# Bu kodni sizga keyingi qadamda Web App sozlamalarida kerak bo'ladi.
"""

# Faqat Long Polling qismi to'liq olib tashlanadi
# if __name__ == "__main__":
#     print("🤖 Bot ishga tushdi...")
#     bot.infinity_polling() # <- Bu qism olib tashlanadi!