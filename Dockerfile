FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /app/bot_data && \
    [ -f /app/user_preferences.json ] || echo '{}' > /app/user_preferences.json

CMD ["python", "main.py"]