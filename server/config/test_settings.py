from config.settings import *  # noqa: F401,F403

# Môi trường test: luôn dùng SQLite và khóa bí mật đủ dài (>= 32 byte)
# để không phụ thuộc file .env và tránh InsecureKeyLengthWarning của PyJWT.
SECRET_KEY = "pytest-only-secret-key-0123456789abcdef0123456789"
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
