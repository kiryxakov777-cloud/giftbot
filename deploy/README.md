# Как вынести бота на сервер (чтобы работал с выключенным ПК)

Бот — это процесс, который постоянно опрашивает Telegram (`getUpdates`). Он обязан
где-то работать. Если ПК выключен, процессу нужен другой дом: VPS, бесплатный хостинг
или телефон 24/7.

## Вариант 1. VPS (рекомендую)

Подходит любой дешёвый сервер с Ubuntu 22.04/24.04: Timeweb, Beget, reg.ru, Aeza,
Hetzner. Минимальный тариф (1 CPU / 1 ГБ RAM) стоит ~150–300 ₽/мес, оплата картой РФ
работает у Timeweb/Beget/reg.ru.

```bash
# 1. Зайти по SSH
ssh root@IP_СЕРВЕРА

# 2. Поставить Python и git
apt update && apt install -y python3 python3-venv python3-pip

# 3. Создать пользователя и папку
useradd -m -s /bin/bash giftbot
mkdir -p /opt/giftbot && chown giftbot:giftbot /opt/giftbot

# 4. Загрузить файлы (с ПК, не на сервере)
#    scp bot.py config.py database.py parser.py netfix.py run.py requirements.txt \
#        root@IP_СЕРВЕРА:/opt/giftbot/
#    либо: scp giftbot-deploy.zip root@IP_СЕРВЕРА:/opt/giftbot/ && cd /opt/giftbot && unzip ...

# 5. Окружение
cd /opt/giftbot
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 6. Файл с токеном
cat > /opt/giftbot/.env <<'EOF'
BOT_TOKEN=ВАШ_ТОКЕН
NFT_IMAGE_URL=https://nft.fragment.com/gift/tophat-23160.large.jpg
DATABASE_PATH=offers.sqlite3
OFFER_TTL_HOURS=8
EOF
chown -R giftbot:giftbot /opt/giftbot
chmod 600 /opt/giftbot/.env

# 7. Сервис (файл giftbot.service рядом с этим README)
cp giftbot.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now giftbot

# 8. Проверка
systemctl status giftbot
journalctl -u giftbot -n 30 --no-pager
tail -f /var/log/giftbot.err.log
```

После `enable` бот поднимается сам при загрузке сервера и перезапускается при падении.

## Вариант 2. Docker (если на сервере есть Docker)

```bash
cd /opt/giftbot
docker build -t giftbot -f deploy/Dockerfile .
docker run -d --name giftbot --restart unless-stopped \
  --env-file .env -v /opt/giftbot/offers.sqlite3:/app/offers.sqlite3 giftbot
docker logs -f giftbot
```

## Вариант 3. Бесплатно — PythonAnywhere

Бесплатный аккаунт даёт одну «always-on task» (бот не засыпает, в отличие от
бесплатных веб-сервисов). Минусы: нет файловой устойчивости сверх аккаунта, лимиты CPU.

1. Зарегистрироваться на pythonanywhere.com.
2. Загрузить файлы через Files (или `git clone`).
3. В Bash-консоли: `pip3 install --user -r requirements.txt`, создать `.env`.
4. Вкладка **Tasks** → Always-on task → команда:
   `python3 /home/ВАШ_ЛОГИН/giftbot/run.py`
5. Логи смотреть там же.

Альтернативы: Fly.io / Railway / Render (нужна карта для верификации, free-план может
засыпать — для long polling нужен именно always-on).

## Про netfix.py

На домашнем ПК провайдер отдаёт битый IP для `api.telegram.org`, поэтому стоит
подмена DNS. На сервере это не требуется, но и не мешает: модуль сам проверяет,
какой адрес отвечает, и при недоступности всех просто отдаёт системный DNS.

Если на сервере нет доступа к Telegram (бывает у некоторых хостеров) — это повод
сменить хостера, а не чинить обход.

## Что нельзя выкладывать в публичный репозиторий

- `.env` (там `BOT_TOKEN`) — только на сервере, `chmod 600`;
- `offers.sqlite3` — база с заявками пользователей.

Добавьте в `.gitignore`:

```
.env
offers.sqlite3
offers.sqlite3-shm
offers.sqlite3-wal
.venv/
__pycache__/
*.log
```
