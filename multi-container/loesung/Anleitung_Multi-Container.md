# Anleitung: Multi-Container-Setup mit Docker Compose

In dieser Anleitung baust du Schritt für Schritt eine Anwendung aus zwei Containern:

- **app**: eine Flask-Webanwendung, die Nachrichten aus der Datenbank liest und anzeigt
- **db**: eine PostgreSQL-Datenbank, die die Nachrichten dauerhaft speichert

Am Ende startest du beides mit einem einzigen Befehl.

## So arbeiten die Teile zusammen

```
 Browser                Docker-Netzwerk "backend"
    │           ┌─────────────────────────────────────┐
    │ :8080     │                                     │
    └──────────►│  app (Flask, Port 5000) ───► db     │
                │                  über den    (PostgreSQL,
                │                  Namen "db"   Port 5432)
                └─────────────────────────────────┬───┘
                                                  │
                                         Volume "db-data"
                                     (Daten bleiben erhalten)
```

- Der Browser erreicht die App über Port **8080** auf deinem Rechner.
- Die App erreicht die Datenbank über den **Servicenamen `db`**. Docker löst diesen Namen im gemeinsamen Netzwerk automatisch auf.
- Die Datenbank ist von außen nicht erreichbar. Sie hat keinen `ports`-Eintrag und braucht auch keinen.

---

## Schritt 1: Projektordner anlegen

```
docker-compose-projekt/
├── compose.yaml
├── .env
├── app/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── src/
│       └── app.py
└── db/
    └── init.sql
```

Kopiere die `app.py` aus der `flask-app-base` nach `app/src/`.

---

## Schritt 2: Datenbank vorbereiten (db/init.sql)

Das offizielle PostgreSQL-Image führt alle `.sql`-Dateien im Ordner `/docker-entrypoint-initdb.d/` beim **ersten** Start automatisch aus.

```sql
CREATE TABLE IF NOT EXISTS messages (
    id      SERIAL PRIMARY KEY,
    message VARCHAR(255)
);

INSERT INTO messages (message) VALUES ('Hallo aus init.sql');
```

Die App legt die Tabelle beim Start zusätzlich selbst an, falls sie noch fehlt. Mit `init.sql` siehst du aber, wie man einer Datenbank im Container Startdaten mitgibt.

> **Wichtig:** Das Skript läuft nur, wenn das Datenverzeichnis noch leer ist. Änderst du `init.sql` später, musst du das Volume einmal löschen (`docker compose down -v`), damit es erneut ausgeführt wird.

---

## Schritt 3: Die App verstehen (app/src/app.py)

Die App hat drei Teile:

| Teil | Aufgabe |
|---|---|
| `get_db_connection()` | baut die Verbindung zur Datenbank auf |
| `init_database()` | legt beim Start die Tabelle `messages` an und schreibt eine erste Nachricht hinein, wenn die Tabelle leer ist |
| Route `/` | liest alle Nachrichten aus der Datenbank und zeigt sie als Liste an |

Der wichtigste Teil für Docker ist die Verbindung. **Alle Zugangsdaten kommen aus Umgebungsvariablen**:

```python
def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME", "demo"),
        user=os.getenv("DB_USER", "demo"),
        password=os.getenv("DB_PASSWORD", "demo"),
        port=os.getenv("DB_PORT", "5432")
    )
```

Der zweite Wert in `os.getenv` ist ein Standardwert für den Fall, dass die Variable fehlt. Im Container setzen wir alle Variablen über die `compose.yaml`. Besonders wichtig ist `DB_HOST`: Im Container darf dort **nicht** `localhost` stehen, sondern der Servicename der Datenbank.

`init_database()` versucht die Verbindung mehrmals, mit zwei Sekunden Pause dazwischen. Die Datenbank braucht beim Start einige Sekunden, und ohne Wiederholung würde die App beim ersten Fehler aufgeben.

Am Ende der Datei steht:

```python
app.run(host="0.0.0.0", port=5000)
```

`0.0.0.0` ist nötig, damit Flask Anfragen von außerhalb des Containers annimmt.

---

## Schritt 4: Abhängigkeiten (app/requirements.txt)

```
Flask>=3.0,<4.0
psycopg2-binary>=2.9,<3.0
```

`psycopg2` ist der Python-Treiber für PostgreSQL. Die Variante `psycopg2-binary` bringt alles mit, was er braucht. Im Image muss also nichts kompiliert werden.

---

## Schritt 5: Dockerfile für die App (app/Dockerfile)

```dockerfile
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ .

EXPOSE 5000

CMD ["python", "app.py"]
```

Die Abhängigkeiten werden vor dem Code kopiert. So bleibt der langsame `pip install` im Build-Cache, wenn du nur `app.py` änderst.

---

## Schritt 6: Zugangsdaten in die .env

```
POSTGRES_USER=app
POSTGRES_PASSWORD=geheim
POSTGRES_DB=notizen
```

Docker Compose liest diese Datei automatisch ein, wenn sie neben der `compose.yaml` liegt. In der `compose.yaml` greifst du mit `${POSTGRES_USER}` usw. darauf zu.

> Die `.env` enthält Passwörter und gehört **nicht** in Git. Für andere legst du stattdessen eine `.env.example` ohne echte Werte an.

---

## Schritt 7: Alles zusammenführen (compose.yaml)

```yaml
services:
  app:
    build: ./app
    ports:
      - "8080:5000"
    environment:
      DB_HOST: db
      DB_PORT: 5432
      DB_NAME: ${POSTGRES_DB}
      DB_USER: ${POSTGRES_USER}
      DB_PASSWORD: ${POSTGRES_PASSWORD}
    depends_on:
      db:
        condition: service_healthy
    networks:
      - backend

  db:
    image: postgres:18
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB}
    volumes:
      - db-data:/var/lib/postgresql
      - ./db/init.sql:/docker-entrypoint-initdb.d/init.sql:ro
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d $${POSTGRES_DB}"]
      interval: 5s
      timeout: 5s
      retries: 5
      start_period: 10s
    networks:
      - backend

networks:
  backend:
    driver: bridge

volumes:
  db-data:
```

### Was die einzelnen Teile bewirken

| Abschnitt | Bedeutung |
|---|---|
| `build: ./app` | Das Image der App wird aus dem Dockerfile im Ordner `app` gebaut. |
| `ports: "8080:5000"` | Port 8080 auf deinem Rechner wird an Port 5000 im Container weitergeleitet. |
| `DB_HOST: db` | Die App findet die Datenbank über deren Servicenamen. |
| `depends_on` mit `service_healthy` | Die App startet erst, wenn die Datenbank wirklich Verbindungen annimmt, nicht nur, wenn ihr Container läuft. |
| `healthcheck` | `pg_isready` prüft alle 5 Sekunden, ob PostgreSQL bereit ist. `$$` sorgt dafür, dass die Variable im Container ausgewertet wird und nicht schon von Compose. |
| `db-data:/var/lib/postgresql` | Die Daten liegen in einem Volume und überleben das Löschen des Containers. Ab PostgreSQL 18 ist das der richtige Pfad. |
| `./db/init.sql:…:ro` | Bind Mount für das Startskript, nur lesend (`ro`). |
| `networks: backend` | Ein eigenes Bridge-Netzwerk, in dem sich beide Services per Namen finden. |

`depends_on` mit Healthcheck und die Wiederholungen in `init_database()` ergänzen sich: Das eine sorgt für den richtigen Startzeitpunkt, das andere fängt kurze Aussetzer ab.

---

## Schritt 8: Starten und testen

Im Ordner `docker-compose-projekt`:

```powershell
docker compose up -d --build
docker compose ps
docker compose logs app
```

- Bei `docker compose ps` sollte die Datenbank nach einigen Sekunden `healthy` sein, und beide Container sollten laufen.
- In den Logs der App steht `Datenbank erfolgreich initialisiert.`

Öffne **http://localhost:8080**. Du siehst:

```
Demo-App
Nachrichten aus der Datenbank:
  • 1: Hallo aus init.sql
```

---

## Schritt 9: Daten speichern und Persistenz prüfen

Die App zeigt Nachrichten nur an. Neue Nachrichten trägst du direkt in der Datenbank ein:

```powershell
docker compose exec db psql -U app -d notizen -c "INSERT INTO messages (message) VALUES ('Meine erste eigene Nachricht');"
```

Lade die Seite neu. Die neue Nachricht erscheint in der Liste.

Jetzt kommt der Test:

```powershell
docker compose down
docker compose up -d
```

Rufe http://localhost:8080 erneut auf. **Deine Nachricht ist noch da**, weil die Daten im Volume `db-data` liegen.

Zum Vergleich:

```powershell
docker compose down -v
docker compose up -d
```

Mit `-v` wird auch das Volume gelöscht. Danach ist nur noch die Nachricht aus `init.sql` vorhanden.

---

## Fehlersuche

| Problem | Ursache | Lösung |
|---|---|---|
| Seite zeigt `Datenbankfehler: could not translate host name` | `DB_HOST` falsch, oder die Services sind nicht im selben Netzwerk | `DB_HOST` muss genau der Servicename sein (`db`). Netzwerk bei beiden Services eintragen. |
| Seite zeigt `Datenbankfehler: connection refused` mit `localhost` | `DB_HOST` ist nicht gesetzt, die App nutzt ihren Standardwert `localhost` | `environment` bei der App prüfen |
| `password authentication failed` | Benutzer oder Passwort in `.env` nach dem ersten Start geändert | PostgreSQL legt den Benutzer nur beim ersten Start an: `docker compose down -v`, dann neu starten |
| `relation "messages" does not exist` | Datenbank war beim Start der App noch nicht bereit | `docker compose logs app` lesen, Healthcheck und `depends_on` prüfen |
| App-Container startet nicht, Datenbank bleibt `unhealthy` | Fehler in den Variablen der Datenbank | `docker compose logs db` lesen |
| Seite im Browser nicht erreichbar | Port vertauscht | `ports: "8080:5000"` prüfen |
| Werte aus `.env` kommen nicht an | `.env` liegt im falschen Ordner | Mit `docker compose config` prüfen, welche Werte Compose verwendet |

## Nützliche Befehle

```powershell
docker compose logs -f              # Logs aller Services live
docker compose logs app             # nur die App
docker compose exec db psql -U app -d notizen -c "SELECT * FROM messages;"   # direkt in die Datenbank schauen
docker volume ls                    # Volumes anzeigen
```
