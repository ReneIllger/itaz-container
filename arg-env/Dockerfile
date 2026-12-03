FROM python:3.12-slim

# Arbeitsverzeichnis im Image
WORKDIR /app

# Zuerst nur die Abhängigkeiten: dieser Layer bleibt im Cache,
# solange sich requirements.txt nicht ändert
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Danach der eigentliche Code
COPY . .

ARG APP_ENV=production
ENV APP_ENV=${APP_ENV}

# Dokumentiert den Port, auf dem Flask lauscht
EXPOSE 5000

CMD ["python", "app.py"]