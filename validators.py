from django.core.exceptions import ValidationError

MAX_FILE_MB = 5


def validate_file_size(file):
    """Juda katta fayllar serverni to'ldirib qo'ymasligi uchun."""
    if file.size > MAX_FILE_MB * 1024 * 1024:
        raise ValidationError(f"Fayl hajmi {MAX_FILE_MB} MB dan oshmasligi kerak.")
