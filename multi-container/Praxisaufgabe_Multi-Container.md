# Praxisaufgabe Mulit-Container Setup mit Compose

**Ziel:** In dieser Übung erstellst du mit Docker Compose eine Anwendung, die aus mehreren miteinander verbundenen Services besteht.

Die Anwendung besteht mindestens aus zwei Services:

- App: Stellt die eigentliche Anwendung bereit und kommuniziert mit der Datenbank.
- Datenbank: Speichert die Anwendungsdaten dauerhaft.

## Anforderungen

Erstelle eine Docker-Compose-Konfiguration, die folgende Anforderungen erfüllt:

- **Mehrere Services:** Die Anwendung besteht mindestens aus einem App-Service und einem Datenbank-Service.
- **Service-Kommunikation:** Die App verbindet sich mit der Datenbank über deren Servicenamen. Verwende dazu ein eigenes Bridge Netzwerk.
- **Persistente Daten:** Die Datenbank speichert ihre Daten in einem Docker Volume oder mit einem Bind mount.
- **Gemeinsamer Start:** Alle Services lassen sich mit einem einzigen Docker-Compose-Befehl starten und stoppen.
- **Konfiguration:** Zugangsdaten und Verbindungsinformationen werden über Umgebungsvariablen konfiguriert.

## Vorschläge

- Nutze für die Datenbank ein postgres Image
- Nutze die flask-app-base als app-basis und integriere eine simplen Datenbank-Abfrage

Die Projektstruktur könnte wie folgt aussehen:
```
docker-compose-projekt/
│
├── compose.yaml
├── .env
│
├── app/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── src/
│       └── app.py
│
└── db/
    └── init.sql
```

## Erfolgskriterien

Die Aufgabe ist abgeschlossen, wenn:

- alle Services erfolgreich gestartet werden können
- die App eine Verbindung zur Datenbank herstellen kann
- Daten in der Datenbank gespeichert und wieder abgerufen werden können
- die Daten nach einem Neustart der Container weiterhin vorhanden sind
