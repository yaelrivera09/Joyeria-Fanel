import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST     = os.getenv("DB_HOST", "localhost")
DB_USER     = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME     = os.getenv("DB_NAME", "joyeria_db")
DB_PORT     = int(os.getenv("DB_PORT", 3307))

SECRET_KEY      = os.getenv("SECRET_KEY", "cambia_esto_en_produccion")
WHATSAPP_PHONE  = os.getenv("WHATSAPP_PHONE", "5217297681449")

# Formatos permitidos y tamaño máximo (20 MB por archivo)
ALLOWED_EXTENSIONS  = {"png", "jpg", "jpeg", "webp", "gif"}
MAX_CONTENT_LENGTH  = int(os.getenv("MAX_CONTENT_LENGTH", 20 * 1024 * 1024))

# Mail
MAIL_USERNAME  = "joyeriafanel@gmail.com"
MAIL_PASSWORD  = "ejaw gtvz hxvu sfpp"
MAIL_FROM_NAME = os.getenv("MAIL_FROM_NAME", "Joyería")
MAIL_SERVER    = "smtp.gmail.com"
MAIL_PORT      = 587
