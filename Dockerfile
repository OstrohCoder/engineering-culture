# Образ сервісу helpdesk кафедри.

FROM python:3.12-slim

WORKDIR /app

# Залежності окремим шаром: зміна коду не перезбирає весь образ.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Конфігурація приходить зі змінних оточення, а не з файлу .env: в образ
# копіюються лише requirements.txt і src/. APP_HOST=0.0.0.0, бо 127.0.0.1
# усередині контейнера недосяжний ззовні.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Процес працює від звичайного користувача, а не від root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Порт і команда запуску: хост і порт беруться зі змінних оточення, як у make run.
EXPOSE 8000
CMD ["python", "-m", "app"]
