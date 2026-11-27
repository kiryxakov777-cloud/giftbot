FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY bot.py config.py database.py parser.py netfix.py run.py ./

# .env монтируется снаружи, чтобы токен не попал в образ
CMD ["python", "run.py"]
