FROM python:3.12-slim

ENV TZ=Europe/Moscow
ENV PYTHONUNBUFFERED=1

# Часовой пояс (бот планирует напоминания в Europe/Moscow)
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

WORKDIR /app

COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app

CMD ["python", "app.py"]
