from pathlib import Path

from django.http import FileResponse, Http404


def send_file(field):
    """FileField'dagi faylni yuklab olish uchun qaytaradi."""
    if not field or not field.storage.exists(field.name):
        raise Http404("Fayl topilmadi.")
    return FileResponse(field.open("rb"), as_attachment=True, filename=Path(field.name).name)
