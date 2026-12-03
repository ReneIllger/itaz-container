FROM python:3.13-slim

WORKDIR /app

# Abhängigkeiten zuerst (Build-Cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Quellcode
COPY src/ .

EXPOSE 5000

CMD ["python", "app.py"]
