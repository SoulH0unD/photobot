import os
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram import types, F
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

# Для безопасности нужно брать из переменной окружения или какогог-то другого источник
BOT_TOKEN = "8709359967:AAHL7xczhKCAYJb1rQr4721i00au7cGFqZY"
PHOTOS_DIR = "photos"
HOSTNAME = "http://127.0.0.1:80"

# Включаем логирование, чтобы не пропустить важные сообщения
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
bot = Bot(token=BOT_TOKEN) 
dp = Dispatcher()


# Проверяем наличие папки photos, если нет создаем
if not os.path.exists(PHOTOS_DIR):
    os.makedirs(PHOTOS_DIR)
    logger.info(f"Создана папка: {PHOTOS_DIR}")

# Добавляем кнопку для получения ссылки на галереб на сайте
keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Получить ссылку")],
    ],
    resize_keyboard=True,
    one_time_keyboard=False
)



# Команда /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    user = message.from_user
    print(user.id)

    await message.answer(
        f"👋 Привет {user.first_name}! Я бот для сохранения фотографий\n\n"
        f"📸 Отправь мне любое фото, и я сохраню его на диск\n"
        f"🖼️ Поддерживаются альбомы с несколькими фото",
        reply_markup=keyboard
    )

# Обработка нажатия кнопки
@dp.message(lambda message: message.text == "Получить ссылку")
async def get_link(message: types.Message):
    text = f'<a href="{HOSTNAME}/gallery/{message.from_user.id}">Нажми сюда</a>, чтобы перейти на сайт.'
    await message.answer(text, parse_mode="HTML")

# Обработка отправки фото
@dp.message(F.photo)
async def handle_photo(message: types.Message):
    try:
        # Получаем фото максимального качества
        photo = message.photo[-1]
        
        # Получаем информацию о файле
        file_info = await bot.get_file(photo.file_id)
        logger.info(f"Получено фото: {file_info} от {message.from_user.id}")
        photos_dir_user = os.path.join(PHOTOS_DIR, str(message.from_user.id))
        if not os.path.exists(photos_dir_user):
            os.makedirs(photos_dir_user)
            logger.info(f"Создана папка: {photos_dir_user}")

        # Создаем уникальное имя файла
        file_name = f"photo_{message.message_id}_{message.from_user.id}_{photo.file_unique_id}.jpg"
        file_path = os.path.join(photos_dir_user, file_name)
        
        # Скачиваем и сохраняем фото
        await bot.download_file(file_info.file_path, file_path)
        
        logger.info(f"Сохранено фото: {file_name} от пользователя {message.from_user.id}")
        
        await message.reply(f"✅ Фото сохранено!\n📁 Имя файла: {file_name}")

        
        
    except Exception as e:
        logger.error(f"Ошибка при сохранении фото: {e}")
        await message.reply("❌ Произошла ошибка при сохранении фото")

# Словарь для хранения альбомов
albums = {}


# Обработка отправки группы фото
@dp.message(F.media_group_id)
async def handle_album(message: Message):


    photos_dir_user = os.path.join(PHOTOS_DIR, str(message.from_user.id))
    if not os.path.exists(photos_dir_user):
        os.makedirs(photos_dir_user)
        logger.info(f"Создана папка: {photos_dir_user}")


    media_group_id = message.media_group_id
    
    if media_group_id not in albums:
        albums[media_group_id] = []
    
    albums[media_group_id].append(message)
    
    # Ждем немного, чтобы собрать все фото из альбома
    await asyncio.sleep(0.5)
    
    if media_group_id in albums:
        album_messages = albums.pop(media_group_id)
        
        saved_count = 0
        for msg in album_messages:
            if msg.photo:
                try:
                    photo = msg.photo[-1]
                    file_info = await bot.get_file(photo.file_id)
                    file_name = f"photo_album_{msg.message_id}_{msg.from_user.id}_{photo.file_unique_id}.jpg"
                    file_path = os.path.join(photos_dir_user, file_name)
                    await bot.download_file(file_info.file_path, file_path)
                    saved_count += 1
                    logger.info(f"Сохранено фото из альбома: {file_name}")
                except Exception as e:
                    logger.error(f"Ошибка при сохранении фото из альбома: {e}")

 

# Запуск процесса поллинга новых апдейтов
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())