import logging
import asyncio
import sqlite3
import random
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram.types import (
    InlineKeyboardButton, 
    KeyboardButton,
    ReplyKeyboardRemove,
    CallbackQuery,
    Message,
    ReplyKeyboardMarkup
)

# --- SOZLAMALAR ---
TOKEN = "8324964241:AAFa9mpKV1axHCd4ylAUKEOa0Y9DdD_nAYU"
CHANNELS = ["@keraklikanaluchun1", "@keraklikanaluchun2", "@keraklikanaluchun3", "@keraklibotim"]  # 4 ta kanal
ADMIN_ID = 6053179118 

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- TIL MATNLARI ---
TEXTS = {
    "uz": {
        "welcome": "👋 Xush kelibsiz! Tilni tanlang:",
        "language_selected": "✅ Til tanlandi: O'zbek",
        "subscribe_channels": "👋 Xush kelibsiz! Botdan foydalanish uchun quyidagi kanallarga a'zo bo'ling:",
        "subscribe_button": "📢 Kanalga a'zo bo'lish",
        "check_button": "✅ Tasdiqlash",
        "not_subscribed": "❌ Hali barcha kanallarga a'zo bo'lmagansiz!",
        "subscription_confirmed": "✅ Obuna tasdiqlandi!",
        "phone_request": "⚠️ Botdan to'liq foydalanish uchun telefon raqamingizni yuboring:",
        "send_phone": "📱 Telefon raqamni yuborish",
        "wrong_phone": "❌ Bu sizning telefon raqamingiz emas! Iltimos, o'z raqamingizni yuboring.",
        "phone_confirmed": "✅ Rahmat! Telefon raqamingiz tasdiqlandi.",
        "can_use_bot": "🎬 Endi botdan to'liq foydalanishingiz mumkin:",
        "send_code": "🎬 Kino kodini yuboring yoki menyudan foydalaning:",
        "random_movie": "🎬 Tasodifiy film",
        "watch_later": "⏰ Keyinroq ko'raman",
        "statistics": "📊 Statistika",
        "help": "❓ Yordam",
        "admin_panel": "⚙️ Admin Panel",
        "random_movie_result": "🎲 **Siz uchun tasodifiy film:**\n\n🎬 Nomi: {title}\n📅 Yili: {year}\n🆔 Kodi: `{code}`",
        "watch_button": "Tomosha qilish 📥",
        "watch_later_button": "⏰ Keyinroq ko'raman",
        "no_movies": "😔 Bazada hozircha kinolar yo'q.",
        "no_favorites": "📭 Sizda hali saqlangan kinolar yo'q.",
        "favorites_list": "⏰ **Siz saqlagan kinolar ro'yxati:**\n\n",
        "added_to_favorites": "✅ Ro'yxatga qo'shildi!",
        "already_in_favorites": "ℹ️ Bu kino allaqachon ro'yxatingizda bor.",
        "movie_not_found": "❌ Kino topilmadi.",
        "movie_found": "🎬 **Kino topildi!**\n\n📌 Nomi: {title}\n📅 Yili: {year}",
        "stats_text": "📊 **Bot statistikasi:**\n\n👤 Foydalanuvchilar: {users}\n🎬 Kinolar: {movies}\n📡 Holat: Onlayn ✅",
        "help_text": "❓ **Yordam kerakmi?**\n\n- Kino ko'rish uchun uning kodini yuboring.\n- Kodlarni kanallarimizdan topishingiz mumkin.\n- Muammo bo'lsa @kamronbekumrtoshevfront ga yozing.",
        "banned": "🚫 Siz ushbu botdan foydalanishdan chetlatilgansiz!",
    },
    "ru": {
        "welcome": "👋 Добро пожаловать! Выберите язык:",
        "language_selected": "✅ Язык выбран: Русский",
        "subscribe_channels": "👋 Добро пожаловать! Для использования бота подпишитесь на следующие каналы:",
        "subscribe_button": "📢 Подписаться на канал",
        "check_button": "✅ Проверить",
        "not_subscribed": "❌ Вы еще не подписались на все каналы!",
        "subscription_confirmed": "✅ Подписка подтверждена!",
        "phone_request": "⚠️ Для полного использования бота отправьте свой номер телефона:",
        "send_phone": "📱 Отправить номер телефона",
        "wrong_phone": "❌ Это не ваш номер телефона! Пожалуйста, отправьте свой номер.",
        "phone_confirmed": "✅ Спасибо! Ваш номер телефона подтвержден.",
        "can_use_bot": "🎬 Теперь вы можете полностью использовать бота:",
        "send_code": "🎬 Отправьте код фильма или используйте меню:",
        "random_movie": "🎬 Случайный фильм",
        "watch_later": "⏰ Посмотрю позже",
        "statistics": "📊 Статистика",
        "help": "❓ Помощь",
        "admin_panel": "⚙️ Админ панель",
        "random_movie_result": "🎲 **Случайный фильм для вас:**\n\n🎬 Название: {title}\n📅 Год: {year}\n🆔 Код: `{code}`",
        "watch_button": "Смотреть 📥",
        "watch_later_button": "⏰ Посмотрю позже",
        "no_movies": "😔 В базе пока нет фильмов.",
        "no_favorites": "📭 У вас пока нет сохраненных фильмов.",
        "favorites_list": "⏰ **Ваш список сохраненных фильмов:**\n\n",
        "added_to_favorites": "✅ Добавлено в список!",
        "already_in_favorites": "ℹ️ Этот фильм уже есть в вашем списке.",
        "movie_not_found": "❌ Фильм не найден.",
        "movie_found": "🎬 **Фильм найден!**\n\n📌 Название: {title}\n📅 Год: {year}",
        "stats_text": "📊 **Статистика бота:**\n\n👤 Пользователей: {users}\n🎬 Фильмов: {movies}\n📡 Статус: Онлайн ✅",
        "help_text": "❓ **Нужна помощь?**\n\n- Для просмотра фильма отправьте его код.\n- Коды можно найти в наших каналах.\n- При проблемах пишите @kamronbekumrtoshevfront.",
        "banned": "🚫 Вы отстранены от использования этого бота!",
    },
    "en": {
        "welcome": "👋 Welcome! Choose a language:",
        "language_selected": "✅ Language selected: English",
        "subscribe_channels": "👋 Welcome! To use the bot, subscribe to the following channels:",
        "subscribe_button": "📢 Subscribe to channel",
        "check_button": "✅ Check",
        "not_subscribed": "❌ You have not subscribed to all channels yet!",
        "subscription_confirmed": "✅ Subscription confirmed!",
        "phone_request": "⚠️ To fully use the bot, send your phone number:",
        "send_phone": "📱 Send phone number",
        "wrong_phone": "❌ This is not your phone number! Please send your own number.",
        "phone_confirmed": "✅ Thank you! Your phone number has been confirmed.",
        "can_use_bot": "🎬 Now you can fully use the bot:",
        "send_code": "🎬 Send movie code or use the menu:",
        "random_movie": "🎬 Random movie",
        "watch_later": "⏰ Watch later",
        "statistics": "📊 Statistics",
        "help": "❓ Help",
        "admin_panel": "⚙️ Admin Panel",
        "random_movie_result": "🎲 **Random movie for you:**\n\n🎬 Title: {title}\n📅 Year: {year}\n🆔 Code: `{code}`",
        "watch_button": "Watch 📥",
        "watch_later_button": "⏰ Watch later",
        "no_movies": "😔 There are no movies in the database yet.",
        "no_favorites": "📭 You don't have any saved movies yet.",
        "favorites_list": "⏰ **Your saved movies list:**\n\n",
        "added_to_favorites": "✅ Added to list!",
        "already_in_favorites": "ℹ️ This movie is already in your list.",
        "movie_not_found": "❌ Movie not found.",
        "movie_found": "🎬 **Movie found!**\n\n📌 Title: {title}\n📅 Year: {year}",
        "stats_text": "📊 **Bot statistics:**\n\n👤 Users: {users}\n🎬 Movies: {movies}\n📡 Status: Online ✅",
        "help_text": "❓ **Need help?**\n\n- To watch a movie, send its code.\n- Codes can be found in our channels.\n- For problems, contact @kamronbekumrtoshevfront.",
        "banned": "🚫 You have been banned from using this bot!",
    }
}

# --- FSM (STATES) ---
class AdminStates(StatesGroup):
    waiting_for_movie_data = State()
    waiting_for_ad_text = State()
    waiting_for_ban_id = State()
    waiting_for_unban_id = State()
    waiting_for_search_id = State()
    waiting_for_delete_movie_id = State()

# --- MA'LUMOTLAR BAZASI (SQLITE) ---

def init_db():
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                joined_at TEXT,
                is_banned INTEGER DEFAULT 0,
                phone_number TEXT,
                language TEXT DEFAULT 'uz'
            )
        """)
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN phone_number TEXT")
        except:
            pass
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN language TEXT DEFAULT 'uz'")
        except:
            pass

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS movies (
                movie_id INTEGER PRIMARY KEY,
                title TEXT,
                year INTEGER,
                url TEXT,
                created_at TEXT
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                movie_id INTEGER,
                UNIQUE(user_id, movie_id)
            )
        """)
        conn.commit()

def add_or_update_user(user_id, username, full_name):
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("""
            INSERT INTO users (user_id, username, full_name, joined_at, is_banned, language) 
            VALUES (?, ?, ?, ?, 0, 'uz')
            ON CONFLICT(user_id) DO UPDATE SET 
                username = excluded.username,
                full_name = excluded.full_name
        """, (user_id, username, full_name, now))
        conn.commit()

def set_user_language(user_id, lang):
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET language = ? WHERE user_id = ?", (lang, user_id))
        conn.commit()

def get_user_language(user_id):
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT language FROM users WHERE user_id = ?", (user_id,))
        result = cursor.fetchone()
        return result[0] if result and result[0] else 'uz'

def save_phone(user_id, phone):
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET phone_number = ? WHERE user_id = ?", (phone, user_id))
        conn.commit()

def get_user(user_id):
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        return cursor.fetchone()

def update_ban_status(user_id, status):
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET is_banned = ? WHERE user_id = ?", (status, user_id))
        conn.commit()

def get_full_stats():
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")
        total_users = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM movies")
        total_movies = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM users WHERE is_banned = 1")
        banned_users = cursor.fetchone()[0]
        
        today = datetime.now().strftime("%Y-%m-%d")
        cursor.execute("SELECT COUNT(*) FROM users WHERE joined_at LIKE ?", (f"{today}%",))
        today_users = cursor.fetchone()[0]
        
        return total_users, total_movies, banned_users, today_users

def get_all_usersdata():
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT user_id, full_name FROM users")
        return cursor.fetchall()

def add_movie_to_db(m_id, title, year, url):
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            cursor.execute("INSERT INTO movies (movie_id, title, year, url, created_at) VALUES (?, ?, ?, ?, ?)", 
                           (m_id, title, year, url, now))
            conn.commit()
            return True
        except:
            return False

def get_random_movie():
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM movies ORDER BY RANDOM() LIMIT 1")
        return cursor.fetchone()

def get_movie(m_id):
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM movies WHERE movie_id = ?", (m_id,))
        return cursor.fetchone()

def get_all_users_list():
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM users WHERE is_banned = 0")
        return [row[0] for row in cursor.fetchall()]

def add_to_favorites(user_id, movie_id):
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO favorites (user_id, movie_id) VALUES (?, ?)", (user_id, movie_id))
            conn.commit()
            return True
        except:
            return False

def get_favorites(user_id):
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT m.movie_id, m.title, m.year 
            FROM favorites f 
            JOIN movies m ON f.movie_id = m.movie_id 
            WHERE f.user_id = ?
        """, (user_id,))
        return cursor.fetchall()

def delete_movie(movie_id):
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        try:
            # Avval favorites dan o'chirish
            cursor.execute("DELETE FROM favorites WHERE movie_id = ?", (movie_id,))
            # Keyin kinoni o'chirish
            cursor.execute("DELETE FROM movies WHERE movie_id = ?", (movie_id,))
            conn.commit()
            return True
        except:
            return False

def get_all_movies():
    with sqlite3.connect("bot_database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT movie_id, title, year FROM movies ORDER BY created_at DESC")
        return cursor.fetchall()

init_db()

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# --- MIDDLEWARE ---
@dp.message.outer_middleware()
async def ban_check_middleware(handler, event, data):
    if isinstance(event, Message):
        user = get_user(event.from_user.id)
        if user and user[4] == 1:
            lang = get_user_language(event.from_user.id)
            await event.answer(TEXTS[lang]["banned"])
            return
    return await handler(event, data)

# --- FUNKSIYALAR ---
async def is_subscribed(user_id: int):
    if user_id == ADMIN_ID: return True
    for ch in CHANNELS:
        try:
            member = await bot.get_chat_member(chat_id=ch, user_id=user_id)
            if member.status in ["left", "kicked"]: return False
        except: return False
    return True

def get_text(user_id: int, key: str, **kwargs):
    lang = get_user_language(user_id)
    text = TEXTS[lang].get(key, TEXTS['uz'].get(key, ''))
    return text.format(**kwargs) if kwargs else text

def main_menu(user_id: int):
    kb = ReplyKeyboardBuilder()
    kb.row(KeyboardButton(text=get_text(user_id, "random_movie")), 
           KeyboardButton(text=get_text(user_id, "watch_later")))
    kb.row(KeyboardButton(text=get_text(user_id, "statistics")), 
           KeyboardButton(text=get_text(user_id, "help")))
    if user_id == ADMIN_ID:
        kb.row(KeyboardButton(text=get_text(user_id, "admin_panel")))
    return kb.as_markup(resize_keyboard=True)

def phone_request_menu(user_id: int):
    kb = ReplyKeyboardBuilder()
    kb.row(KeyboardButton(text=get_text(user_id, "send_phone"), request_contact=True))
    return kb.as_markup(resize_keyboard=True, one_time_keyboard=True)

def admin_panel_menu():
    kb = ReplyKeyboardBuilder()
    kb.row(KeyboardButton(text="➕ Kino qo'shish"), KeyboardButton(text="🗑 Kino o'chirish"))
    kb.row(KeyboardButton(text="🎬 Kinolar ro'yxati"), KeyboardButton(text="📢 Reklama yuborish"))
    kb.row(KeyboardButton(text="🚫 Bloklash"), KeyboardButton(text="🔓 Blokdan ochish"))
    kb.row(KeyboardButton(text="👥 Foydalanuvchilar ro'yxati"), KeyboardButton(text="🔍 Foydalanuvchini qidirish"))
    kb.row(KeyboardButton(text="📊 Batafsil Statistika"), KeyboardButton(text="🔙 Ortga"))
    kb.adjust(2)
    return kb.as_markup(resize_keyboard=True)

# --- FOYDALANUVCHI QISMI ---

@dp.message(Command("start"))
async def cmd_start(message: Message):
    user = get_user(message.from_user.id)
    
    # Agar foydalanuvchi yangi bo'lsa yoki til tanlamagan bo'lsa
    if not user or not user[6]:
        add_or_update_user(message.from_user.id, message.from_user.username, message.from_user.full_name)
        
        # Til tanlash tugmalari
        kb = InlineKeyboardBuilder()
        kb.row(InlineKeyboardButton(text="🇺🇿 O'zbek", callback_data="lang_uz"))
        kb.row(InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"))
        kb.row(InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en"))
        
        return await message.answer("👋 Xush kelibsiz! / Добро пожаловать! / Welcome!\n\nTilni tanlang / Выберите язык / Choose language:", 
                                   reply_markup=kb.as_markup())
    
    # Agar til tanlangan bo'lsa, obuna tekshirish
    if not await is_subscribed(message.from_user.id):
        builder = InlineKeyboardBuilder()
        for ch in CHANNELS:
            builder.row(InlineKeyboardButton(text=get_text(message.from_user.id, "subscribe_button"), 
                                           url=f"https://t.me/{ch[1:]}"))
        builder.row(InlineKeyboardButton(text=get_text(message.from_user.id, "check_button"), 
                                       callback_data="check_sub_final"))
        return await message.answer(get_text(message.from_user.id, "subscribe_channels"), 
                                   reply_markup=builder.as_markup())
    
    # Telefon raqam tekshirish
    if not user or not user[5]:
        return await message.answer(get_text(message.from_user.id, "phone_request"), 
                                   reply_markup=phone_request_menu(message.from_user.id))

    await message.answer(get_text(message.from_user.id, "send_code"), 
                        reply_markup=main_menu(message.from_user.id))

@dp.callback_query(F.data.startswith("lang_"))
async def cb_language_select(call: CallbackQuery):
    lang = call.data.split("_")[1]
    set_user_language(call.from_user.id, lang)
    
    await call.message.edit_text(TEXTS[lang]["language_selected"])
    await asyncio.sleep(1)
    
    # Obuna tekshirish
    if not await is_subscribed(call.from_user.id):
        builder = InlineKeyboardBuilder()
        for ch in CHANNELS:
            builder.row(InlineKeyboardButton(text=get_text(call.from_user.id, "subscribe_button"), 
                                           url=f"https://t.me/{ch[1:]}"))
        builder.row(InlineKeyboardButton(text=get_text(call.from_user.id, "check_button"), 
                                       callback_data="check_sub_final"))
        await call.message.answer(get_text(call.from_user.id, "subscribe_channels"), 
                                reply_markup=builder.as_markup())
    else:
        user = get_user(call.from_user.id)
        if not user or not user[5]:
            await call.message.answer(get_text(call.from_user.id, "phone_request"), 
                                    reply_markup=phone_request_menu(call.from_user.id))
        else:
            await call.message.answer(get_text(call.from_user.id, "send_code"), 
                                    reply_markup=main_menu(call.from_user.id))

@dp.callback_query(F.data == "check_sub_final")
async def cb_check_sub(call: CallbackQuery):
    if await is_subscribed(call.from_user.id):
        add_or_update_user(call.from_user.id, call.from_user.username, call.from_user.full_name)
        user = get_user(call.from_user.id)
        if not user or not user[5]:
            await call.message.delete()
            await call.message.answer(get_text(call.from_user.id, "subscription_confirmed") + "\n" + 
                                    get_text(call.from_user.id, "phone_request"), 
                                    reply_markup=phone_request_menu(call.from_user.id))
        else:
            await call.message.delete()
            await call.message.answer(get_text(call.from_user.id, "send_code"), 
                                    reply_markup=main_menu(call.from_user.id))
    else:
        await call.answer(get_text(call.from_user.id, "not_subscribed"), show_alert=True)

@dp.message(F.contact)
async def contact_handler(message: Message):
    if message.contact.user_id != message.from_user.id:
        return await message.answer(get_text(message.from_user.id, "wrong_phone"))
    
    save_phone(message.from_user.id, message.contact.phone_number)
    await message.answer(get_text(message.from_user.id, "phone_confirmed"), 
                        reply_markup=ReplyKeyboardRemove())
    await message.answer(get_text(message.from_user.id, "can_use_bot"), 
                        reply_markup=main_menu(message.from_user.id))

@dp.callback_query(F.data.startswith("fav_"))
async def cb_add_to_fav(call: CallbackQuery):
    m_id = int(call.data.split("_")[1])
    if add_to_favorites(call.from_user.id, m_id):
        await call.answer(get_text(call.from_user.id, "added_to_favorites"), show_alert=True)
    else:
        await call.answer(get_text(call.from_user.id, "already_in_favorites"), show_alert=True)

@dp.callback_query(F.data.startswith("get_"))
async def cb_get_movie_from_fav(call: CallbackQuery):
    m_id = int(call.data.split("_")[1])
    m = get_movie(m_id)
    if m:
        kb = InlineKeyboardBuilder()
        kb.add(InlineKeyboardButton(text=get_text(call.from_user.id, "watch_button"), url=m[3]))
        await call.message.answer(f"🎬 **Kino:** {m[1]} ({m[2]})\n🆔 Kodi: `{m[0]}`", 
                                reply_markup=kb.as_markup(), parse_mode="Markdown")
        await call.answer()
    else:
        await call.answer(get_text(call.from_user.id, "movie_not_found"))

# --- ADMIN PANEL ---

@dp.message(F.text == "⚙️ Admin Panel", F.from_user.id == ADMIN_ID)
async def admin_entry(message: Message):
    await message.answer("🛠 Admin boshqaruv paneliga xush kelibsiz:", reply_markup=admin_panel_menu())

@dp.message(F.text == "📊 Batafsil Statistika", F.from_user.id == ADMIN_ID)
async def admin_detailed_stats(message: Message):
    total_u, total_m, banned_u, today_u = get_full_stats()
    text = (f"📈 **Kengaytirilgan statistika:**\n\n"
            f"👥 Jami foydalanuvchilar: {total_u}\n"
            f"🆕 Bugun qo'shilganlar: {today_u}\n"
            f"🎬 Jami kinolar: {total_m}\n"
            f"🚫 Bloklanganlar: {banned_u}")
    
    # Bloklangan foydalanuvchilar ro'yxati
    if banned_u > 0:
        with sqlite3.connect("bot_database.db") as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT user_id, full_name FROM users WHERE is_banned = 1")
            banned_users = cursor.fetchall()
        
        text += "\n\n🚫 **Bloklangan foydalanuvchilar:**\n"
        for user in banned_users[:20]:  # Birinchi 20 tani ko'rsatish
            text += f"├ ID: `{user[0]}` - {user[1]}\n"
        
        if banned_u > 20:
            text += f"└ ... va yana {banned_u - 20} ta\n"
    
    await message.answer(text, parse_mode="Markdown")

@dp.message(F.text == "🎬 Kinolar ro'yxati", F.from_user.id == ADMIN_ID)
async def admin_movies_list(message: Message):
    movies = get_all_movies()
    if not movies:
        return await message.answer("📭 Bazada kinolar yo'q.")
    
    text = "🎬 **Kinolar ro'yxati:**\n\n"
    for m in movies[:50]:  # Birinchi 50 ta
        text += f"🆔 `{m[0]}` - {m[1]} ({m[2]})\n"
    
    if len(movies) > 50:
        text += f"\n... va yana {len(movies) - 50} ta kino"
    
    await message.answer(text, parse_mode="Markdown")

@dp.message(F.text == "🗑 Kino o'chirish", F.from_user.id == ADMIN_ID)
async def admin_delete_movie_start(message: Message, state: FSMContext):
    await message.answer("O'chirmoqchi bo'lgan kino kodini (ID) yuboring:")
    await state.set_state(AdminStates.waiting_for_delete_movie_id)

@dp.message(AdminStates.waiting_for_delete_movie_id)
async def admin_delete_movie_process(message: Message, state: FSMContext):
    if message.text.isdigit():
        movie_id = int(message.text)
        movie = get_movie(movie_id)
        
        if movie:
            if delete_movie(movie_id):
                await message.answer(f"✅ Kino muvaffaqiyatli o'chirildi!\n🎬 {movie[1]} ({movie[2]})")
            else:
                await message.answer("❌ Kino o'chirishda xatolik yuz berdi.")
        else:
            await message.answer("❌ Bunday kodli kino topilmadi.")
    else:
        await message.answer("❌ Iltimos faqat raqamlardan iborat kino kodini yuboring.")
    await state.clear()

@dp.message(F.text == "👥 Foydalanuvchilar ro'yxati", F.from_user.id == ADMIN_ID)
async def admin_users_list(message: Message):
    users = get_all_usersdata()
    if not users:
        return await message.answer("Bazada foydalanuvchilar yo'q.")
    text = "👥 **Foydalanuvchilar ro'yxati:**\n\n"
    for u in users[:50]:
        text += f"🆔 `{u[0]}` - {u[1]}\n"
    await message.answer(text, parse_mode="Markdown")

@dp.message(F.text == "➕ Kino qo'shish", F.from_user.id == ADMIN_ID)
async def admin_add_movie_start(message: Message, state: FSMContext):
    await message.answer("Kino ma'lumotlarini quyidagi formatda yuboring:\n\n`Kod | Nomi | Yili | Link`", 
                        parse_mode="Markdown")
    await state.set_state(AdminStates.waiting_for_movie_data)

@dp.message(AdminStates.waiting_for_movie_data)
async def admin_add_movie_process(message: Message, state: FSMContext):
    try:
        data = message.text.split("|")
        m_id, title, year, url = int(data[0].strip()), data[1].strip(), int(data[2].strip()), data[3].strip()
        if add_movie_to_db(m_id, title, year, url):
            await message.answer(f"✅ Kino muvaffaqiyatli qo'shildi!\n🎬 {title} ({year})")
        else:
            await message.answer("❌ Xato: Bu kod bazada mavjud.")
    except:
        await message.answer("❌ Noto'g'ri format.")
    await state.clear()

@dp.message(F.text == "🚫 Bloklash", F.from_user.id == ADMIN_ID)
async def admin_ban_start(message: Message, state: FSMContext):
    await message.answer("Bloklamoqchi bo'lgan foydalanuvchi ID raqamini yuboring:")
    await state.set_state(AdminStates.waiting_for_ban_id)

@dp.message(AdminStates.waiting_for_ban_id)
async def admin_ban_process(message: Message, state: FSMContext):
    if message.text.isdigit():
        update_ban_status(int(message.text), 1)
        await message.answer(f"🚫 Foydalanuvchi {message.text} bloklandi.")
    else:
        await message.answer("❌ Iltimos faqat raqamlardan iborat ID yuboring.")
    await state.clear()

@dp.message(F.text == "🔓 Blokdan ochish", F.from_user.id == ADMIN_ID)
async def admin_unban_start(message: Message, state: FSMContext):
    await message.answer("Blokdan ochmoqchi bo'lgan foydalanuvchi ID raqamini yuboring:")
    await state.set_state(AdminStates.waiting_for_unban_id)

@dp.message(AdminStates.waiting_for_unban_id)
async def admin_unban_process(message: Message, state: FSMContext):
    if message.text.isdigit():
        update_ban_status(int(message.text), 0)
        await message.answer(f"🔓 Foydalanuvchi {message.text} blokdan ochildi.")
    else:
        await message.answer("❌ Iltimos faqat raqamlardan iborat ID yuboring.")
    await state.clear()

@dp.message(F.text == "🔍 Foydalanuvchini qidirish", F.from_user.id == ADMIN_ID)
async def admin_search_start(message: Message, state: FSMContext):
    await message.answer("Foydalanuvchi ID raqamini yuboring:")
    await state.set_state(AdminStates.waiting_for_search_id)

@dp.message(AdminStates.waiting_for_search_id)
async def admin_search_process(message: Message, state: FSMContext):
    if message.text.isdigit():
        uid = int(message.text)
        user_db = get_user(uid)
        
        if user_db:
            status = "Bloklangan 🚫" if user_db[4] == 1 else "Faol ✅"
            lang_name = {"uz": "O'zbek", "ru": "Русский", "en": "English"}.get(user_db[6], "O'zbek")
            info_text = (f"🔍 **Foydalanuvchi topildi:**\n\n"
                        f"🆔 ID: `{user_db[0]}`\n"
                        f"👤 Ism: {user_db[2]}\n"
                        f"🌐 Username: @{user_db[1] if user_db[1] else 'Mavjud emas'}\n"
                        f"🛡 Holat: {status}\n"
                        f"📞 Tel: {user_db[5] if user_db[5] else 'Yuborilmagan'}\n"
                        f"🌍 Til: {lang_name}\n"
                        f"📅 Qo'shilgan: {user_db[3]}")
            
            await message.answer(info_text, parse_mode="Markdown")
        else:
            await message.answer("❌ Bazada bunday ID ga ega foydalanuvchi topilmadi.")
    else:
        await message.answer("❌ Iltimos faqat ID raqamini yuboring.")
    await state.clear()

@dp.message(F.text == "📢 Reklama yuborish", F.from_user.id == ADMIN_ID)
async def admin_ad_start(message: Message, state: FSMContext):
    await message.answer("Reklama xabarini yuboring:")
    await state.set_state(AdminStates.waiting_for_ad_text)

@dp.message(AdminStates.waiting_for_ad_text)
async def admin_ad_process(message: Message, state: FSMContext):
    users = get_all_users_list()
    success = 0
    for uid in users:
        try:
            await message.copy_to(chat_id=uid)
            success += 1
            await asyncio.sleep(0.05)
        except: 
            pass
    await message.answer(f"✅ Reklama yuborildi.\n📊 {success} ta foydalanuvchiga muvaffaqiyatli yetkazildi.")
    await state.clear()

@dp.message(F.text == "🔙 Ortga")
async def admin_exit(message: Message):
    await message.answer("Asosiy menyuga qaytdingiz.", reply_markup=main_menu(message.from_user.id))

# --- ODDIY HANDLERLAR ---

@dp.message(F.text)
async def text_handler(message: Message):
    user_id = message.from_user.id
    text = message.text
    
    # Tasodifiy film
    if text in [get_text(user_id, "random_movie"), "🎬 Tasodifiy film", "🎬 Случайный фильм", "🎬 Random movie"]:
        if not await is_subscribed(user_id): return
        
        movie = get_random_movie()
        if movie:
            kb = InlineKeyboardBuilder()
            kb.row(InlineKeyboardButton(text=get_text(user_id, "watch_button"), url=movie[3]))
            kb.row(InlineKeyboardButton(text=get_text(user_id, "watch_later_button"), 
                                      callback_data=f"fav_{movie[0]}"))
            await message.answer(get_text(user_id, "random_movie_result", 
                                        title=movie[1], year=movie[2], code=movie[0]), 
                               reply_markup=kb.as_markup(), parse_mode="Markdown")
        else:
            await message.answer(get_text(user_id, "no_movies"))
    
    # Keyinroq ko'raman
    elif text in [get_text(user_id, "watch_later"), "⏰ Keyinroq ko'raman", "⏰ Посмотрю позже", "⏰ Watch later"]:
        if not await is_subscribed(user_id): return
        
        favs = get_favorites(user_id)
        if not favs:
            return await message.answer(get_text(user_id, "no_favorites"))
        
        text_msg = get_text(user_id, "favorites_list")
        kb = InlineKeyboardBuilder()
        for m_id, title, year in favs:
            text_msg += f"🔹 {title} ({year}) - Kod: `{m_id}`\n"
            kb.row(InlineKeyboardButton(text=f"🎬 {title}", callback_data=f"get_{m_id}"))
        
        await message.answer(text_msg, reply_markup=kb.as_markup(), parse_mode="Markdown")
    
    # Statistika
    elif text in [get_text(user_id, "statistics"), "📊 Statistika", "📊 Статистика", "📊 Statistics"]:
        total_u, total_m, _, _ = get_full_stats()
        await message.answer(get_text(user_id, "stats_text", users=total_u, movies=total_m), 
                           parse_mode="Markdown")
    
    # Yordam
    elif text in [get_text(user_id, "help"), "❓ Yordam", "❓ Помощь", "❓ Help"]:
        await message.answer(get_text(user_id, "help_text"), parse_mode="Markdown")
    
    # Kino kodi bilan qidirish
    elif text.isdigit():
        if not await is_subscribed(user_id): return
        
        user = get_user(user_id)
        if not user or not user[5]:
            return await message.answer(get_text(user_id, "phone_request"), 
                                      reply_markup=phone_request_menu(user_id))
        
        m = get_movie(int(text))
        if m:
            kb = InlineKeyboardBuilder()
            kb.row(InlineKeyboardButton(text=get_text(user_id, "watch_button"), url=m[3]))
            kb.row(InlineKeyboardButton(text=get_text(user_id, "watch_later_button"), 
                                      callback_data=f"fav_{m[0]}"))
            await message.answer(get_text(user_id, "movie_found", title=m[1], year=m[2]), 
                               reply_markup=kb.as_markup(), parse_mode="Markdown")
        else:
            await message.answer(get_text(user_id, "movie_not_found"))

async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())