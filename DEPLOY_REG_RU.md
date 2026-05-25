# Инструкция по развертыванию Django приложения на хостинге reg.ru

## Варианты хостинга reg.ru

Reg.ru предлагает несколько типов хостинга:

1. **VPS/VDS** (рекомендуется для Django) - виртуальный сервер с полным доступом
2. **Облачные серверы** - масштабируемое решение
3. **Виртуальный хостинг** - НЕ подходит для Django

Для Django приложения **обязательно нужен VPS/VDS**, так как требуется:
- Установка Python и зависимостей
- Доступ к PostgreSQL
- Настройка веб-сервера (Nginx + Gunicorn/uWSGI)
- Управление процессами

## Пошаговая инструкция развертывания

### Шаг 1: Подготовка проекта

#### 1.1. Обновите настройки для продакшена

Создайте файл `autosalon/settings_production.py` или измените `settings.py`:

```python
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# Безопасность
SECRET_KEY = os.getenv('SECRET_KEY')  # ОБЯЗАТЕЛЬНО измените!
DEBUG = False
ALLOWED_HOSTS = ['ваш-домен.ru', 'www.ваш-домен.ru', 'IP-адрес-сервера']

# База данных
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME'),
        'USER': os.getenv('DB_USER'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'HOST': os.getenv('DB_HOST', 'localhost'),
        'PORT': os.getenv('DB_PORT', '5432'),
    }
}

# Статические файлы
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Безопасность для HTTPS
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
```

#### 1.2. Создайте файл `.env` для продакшена

```bash
SECRET_KEY=ваш-очень-длинный-случайный-ключ-для-продакшена
DB_NAME=autosalon_db
DB_USER=postgres
DB_PASSWORD=надежный-пароль
DB_HOST=localhost
DB_PORT=5432
```

**Важно:** Сгенерируйте новый SECRET_KEY:
```python
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())
```

#### 1.3. Обновите requirements.txt

Убедитесь, что файл содержит все зависимости:
```
Django>=6.0
psycopg2-binary
python-dotenv==1.0.0
Pillow
gunicorn
```

### Шаг 2: Подключение к серверу

#### 2.1. Получите доступ к VPS

После покупки VPS в reg.ru вы получите:
- IP-адрес сервера
- Логин и пароль (или SSH ключ)
- Доступ к панели управления

#### 2.2. Подключитесь по SSH

```bash
ssh root@ваш-ip-адрес
```

или с указанием пользователя:
```bash
ssh username@ваш-ip-адрес
```

### Шаг 3: Установка необходимого ПО на сервере

#### 3.1. Обновите систему (для Ubuntu/Debian)

```bash
apt update
apt upgrade -y
```

#### 3.2. Установите Python и необходимые пакеты

```bash
apt install python3 python3-pip python3-venv python3-dev -y
apt install postgresql postgresql-contrib -y
apt install nginx -y
apt install git -y
apt install build-essential libpq-dev -y
```

#### 3.3. Создайте пользователя для приложения (рекомендуется)

```bash
adduser django
usermod -aG sudo django
su - django
```

### Шаг 4: Настройка PostgreSQL

#### 4.1. Создайте базу данных и пользователя

```bash
sudo -u postgres psql
```

В psql выполните:
```sql
CREATE DATABASE autosalon_db;
CREATE USER autosalon_user WITH PASSWORD 'надежный-пароль';
ALTER ROLE autosalon_user SET client_encoding TO 'utf8';
ALTER ROLE autosalon_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE autosalon_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE autosalon_db TO autosalon_user;
\q
```

#### 4.2. Настройте PostgreSQL для удаленного доступа (если нужно)

Отредактируйте `/etc/postgresql/*/main/pg_hba.conf` и `/etc/postgresql/*/main/postgresql.conf`

### Шаг 5: Загрузка проекта на сервер

#### 5.1. Клонируйте проект (если используете Git)

```bash
cd /home/django
git clone https://github.com/ваш-username/автосалон.git
cd автосалон
```

#### 5.2. Или загрузите через SCP/SFTP

С вашего локального компьютера:
```bash
scp -r /Users/a1/Documents/автосалон django@ваш-ip:/home/django/
```

Или используйте FileZilla/WinSCP для загрузки файлов.

### Шаг 6: Настройка Django приложения

#### 6.1. Создайте виртуальное окружение

```bash
cd /home/django/автосалон
python3 -m venv venv
source venv/bin/activate
```

#### 6.2. Установите зависимости

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### 6.3. Настройте переменные окружения

```bash
nano .env
```

Вставьте настройки из шага 1.2

#### 6.4. Примените миграции

```bash
python manage.py migrate
```

#### 6.5. Соберите статические файлы

```bash
python manage.py collectstatic --noinput
```

#### 6.6. Создайте суперпользователя

```bash
python manage.py createsuperuser
```

#### 6.7. Загрузите тестовые данные (опционально)

```bash
psql -U autosalon_user -d autosalon_db -f insert_data.sql
python manage.py fix_sequences
```

### Шаг 7: Настройка Gunicorn

#### 7.1. Создайте файл для Gunicorn

```bash
nano /home/django/автосалон/gunicorn_config.py
```

Содержимое:
```python
bind = "127.0.0.1:8000"
workers = 3
worker_class = "sync"
timeout = 120
keepalive = 5
max_requests = 1000
max_requests_jitter = 50
```

#### 7.2. Протестируйте Gunicorn

```bash
cd /home/django/автосалон
source venv/bin/activate
gunicorn autosalon.wsgi:application --config gunicorn_config.py
```

Если работает, остановите (Ctrl+C).

### Шаг 8: Настройка systemd (для автозапуска)

#### 8.1. Создайте systemd сервис

```bash
sudo nano /etc/systemd/system/autosalon.service
```

Содержимое:
```ini
[Unit]
Description=Gunicorn для автосалон Django
After=network.target

[Service]
User=django
Group=django
WorkingDirectory=/home/django/автосалон
Environment="PATH=/home/django/автосалон/venv/bin"
ExecStart=/home/django/автосалон/venv/bin/gunicorn \
          --config /home/django/автосалон/gunicorn_config.py \
          autosalon.wsgi:application

[Install]
WantedBy=multi-user.target
```

#### 8.2. Запустите сервис

```bash
sudo systemctl daemon-reload
sudo systemctl start autosalon
sudo systemctl enable autosalon
sudo systemctl status autosalon
```

### Шаг 9: Настройка Nginx

#### 9.1. Создайте конфигурацию Nginx

```bash
sudo nano /etc/nginx/sites-available/autosalon
```

Содержимое:
```nginx
server {
    listen 80;
    server_name ваш-домен.ru www.ваш-домен.ru;

    # Редирект на HTTPS (после установки SSL)
    # return 301 https://$server_name$request_uri;

    # Для временного использования без SSL (удалите после установки SSL)
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /home/django/автосалон/staticfiles/;
    }

    location /media/ {
        alias /home/django/автосалон/media/;
    }

    client_max_body_size 100M;
}
```

#### 9.2. Активируйте конфигурацию

```bash
sudo ln -s /etc/nginx/sites-available/autosalon /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Шаг 10: Настройка SSL (HTTPS) через Let's Encrypt

#### 10.1. Установите Certbot

```bash
sudo apt install certbot python3-certbot-nginx -y
```

#### 10.2. Получите SSL сертификат

```bash
sudo certbot --nginx -d ваш-домен.ru -d www.ваш-домен.ru
```

#### 10.3. Автоматическое обновление

```bash
sudo certbot renew --dry-run
```

### Шаг 11: Настройка файрвола

```bash
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### Шаг 12: Настройка домена в reg.ru

1. Зайдите в панель управления reg.ru
2. Перейдите в раздел "Домены"
3. Выберите ваш домен
4. В разделе "DNS-серверы" укажите:
   - Тип: A
   - Имя: @ (или оставьте пустым)
   - Значение: IP-адрес вашего VPS
   - TTL: 3600

5. Добавьте запись для www:
   - Тип: A
   - Имя: www
   - Значение: IP-адрес вашего VPS
   - TTL: 3600

## Полезные команды

### Управление сервисом

```bash
sudo systemctl start autosalon    # Запустить
sudo systemctl stop autosalon     # Остановить
sudo systemctl restart autosalon  # Перезапустить
sudo systemctl status autosalon   # Статус
```

### Просмотр логов

```bash
sudo journalctl -u autosalon -f           # Логи Gunicorn
sudo tail -f /var/log/nginx/error.log     # Логи Nginx (ошибки)
sudo tail -f /var/log/nginx/access.log    # Логи Nginx (доступ)
```

### Обновление кода

```bash
cd /home/django/автосалон
source venv/bin/activate
git pull  # или загрузите новые файлы
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart autosalon
```

## Решение проблем

### Приложение не запускается

1. Проверьте логи: `sudo journalctl -u autosalon -n 50`
2. Проверьте права доступа к файлам
3. Убедитесь, что база данных доступна
4. Проверьте настройки в `.env`

### Nginx возвращает 502 Bad Gateway

1. Проверьте, что Gunicorn запущен: `sudo systemctl status autosalon`
2. Проверьте порт в конфигурации Nginx
3. Проверьте логи Nginx: `sudo tail -f /var/log/nginx/error.log`

### Статические файлы не загружаются

1. Убедитесь, что выполнили `collectstatic`
2. Проверьте права доступа: `sudo chown -R django:django /home/django/автосалон/staticfiles`
3. Проверьте конфигурацию Nginx для `/static/`

### Медиа файлы не загружаются

1. Проверьте права доступа: `sudo chown -R django:django /home/django/автосалон/media`
2. Проверьте конфигурацию Nginx для `/media/`
3. Убедитесь, что директория существует

## Альтернативный вариант: Использование reg.ru Cloud (если доступен)

Если reg.ru предлагает управляемый хостинг с поддержкой Python:

1. Загрузите файлы через FTP/SFTP
2. Настройте базу данных через панель управления
3. Установите зависимости через встроенный менеджер пакетов
4. Настройте точки входа (entry points) для Gunicorn/uWSGI

## Безопасность

⚠️ **ВАЖНО для продакшена:**

1. Измените `SECRET_KEY` на случайный ключ
2. Установите `DEBUG = False`
3. Настройте `ALLOWED_HOSTS`
4. Используйте HTTPS (SSL)
5. Настройте регулярное резервное копирование базы данных
6. Обновляйте систему и зависимости регулярно
7. Используйте надежные пароли для базы данных

## Резервное копирование

### Автоматическое резервное копирование базы данных

Создайте скрипт `/home/django/backup.sh`:

```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/home/django/backups"
mkdir -p $BACKUP_DIR
pg_dump -U autosalon_user autosalon_db > $BACKUP_DIR/backup_$DATE.sql
find $BACKUP_DIR -name "backup_*.sql" -mtime +7 -delete
```

Добавьте в cron:
```bash
crontab -e
# Добавьте строку:
0 2 * * * /home/django/backup.sh
```

## Полезные ссылки

- [Документация Django по развертыванию](https://docs.djangoproject.com/en/stable/howto/deployment/)
- [Gunicorn документация](https://gunicorn.org/)
- [Nginx документация](https://nginx.org/ru/docs/)
- [Let's Encrypt](https://letsencrypt.org/)
