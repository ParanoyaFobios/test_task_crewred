#!/bin/sh
set -e

if [ -n "$DATABASE_PATH" ]; then
  mkdir -p "$(dirname "$DATABASE_PATH")"
fi

python manage.py migrate --noinput

if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
  python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
username = '${DJANGO_SUPERUSER_USERNAME}'
if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(
        username=username,
        email='${DJANGO_SUPERUSER_EMAIL:-api@example.com}',
        password='${DJANGO_SUPERUSER_PASSWORD}',
    )
    print(f'Created API user: {username}')
else:
    print(f'API user already exists: {username}')
"
fi

exec "$@"
