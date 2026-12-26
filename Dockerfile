FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN rm -rf /app/bot_data && mkdir -p /app/bot_data
CMD ["python", "main.py"]