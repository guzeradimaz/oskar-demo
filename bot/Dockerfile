FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TZ=Europe/Minsk
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY oskar_bot ./oskar_bot
COPY config.json faq.json ./
RUN python -m oskar_bot.main --check
ENV DB_PATH=/app/state/oskar.db HTTP_HOST=0.0.0.0 HTTP_PORT=8821
RUN useradd -m bot && mkdir -p /app/state && chown bot /app/state
USER bot
EXPOSE 8821
CMD ["python", "-m", "oskar_bot.main"]
