#!/usr/bin/env bash
# Hosting (Render) loyihani yig'ishda shu faylni ishga tushiradi
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate

# DEMO_DATA=1 bo'lsa, namunaviy ma'lumotlar yoziladi
if [ "$DEMO_DATA" = "1" ]; then
  python manage.py seed
fi
