import os
import logging
from flask import Flask, request, render_template, send_from_directory
from flask_cors import CORS

PHOTOS_DIR = "photos"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'bmp', 'svg'}

def get_images_list(photos_dir):
    logger.info(f"{photos_dir}")
    """Получает список всех изображений из папки"""
    images = []
    
    if not os.path.isdir(photos_dir):
        return "Directory not found", 404
    
    # Проходим по всем файлам в папке
    for filename in os.listdir(photos_dir):
        # Проверяем расширение файла
        if '.' in filename:
            ext = filename.rsplit('.', 1)[1].lower()
            if ext in ALLOWED_EXTENSIONS:
                images.append(filename)
    
    # Сортируем изображения по имени
    images.sort()
    return images


app = Flask(__name__)
CORS(app)



@app.route('/')
def index():
    return f"Ваш IP: {request.remote_addr}"

# Маршрут для отображения фотографий пользователя
@app.route('/gallery/<id>', methods=['GET'])
def get_photos(id):
    photos_dir_user = os.path.join(PHOTOS_DIR, id)
    images = get_images_list(photos_dir_user)
    return render_template('gallery.html', images=images, id = id)


# Маршрут загруски фото с диска
@app.route('/gallery/<id>/<filename>')
def get_image(id, filename):
    """Отдает конкретное изображение"""
    photos_dir_user = os.path.join(PHOTOS_DIR, id)
    return send_from_directory(photos_dir_user, filename)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80)
    logger.info(f"Сервер запущен.")