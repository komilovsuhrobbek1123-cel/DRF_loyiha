"""seed buyrug'i uchun yordamchi. Haqiqiy loyihada namunaviy foydalanuvchilarni o'chiring."""
from users.models import User

DEMO_PASSWORD = "Demo#2026"


def demo_user(username, role):
    user, created = User.objects.get_or_create(
        username=username, defaults={"email": f"{username}@example.com", "role": role}
    )
    if created:
        user.set_password(DEMO_PASSWORD)
        user.save()
    return user
