from django.conf import settings
from django.core.files.storage import FileSystemStorage


class PrivateStorage(FileSystemStorage):
    """Yopiq fayllar: to'g'ridan-to'g'ri havola yo'q, faqat API orqali beriladi."""

    def __init__(self):
        super().__init__(location=settings.PRIVATE_MEDIA_ROOT)

    def url(self, name):
        return ""


def private_storage():
    return PrivateStorage()
