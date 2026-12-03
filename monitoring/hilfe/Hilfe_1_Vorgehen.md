# Hilfe 1: Schritt für Schritt vorgehen

Diese Hilfe verrät dir keine Lösung. Sie zeigt dir, in welcher Reihenfolge du am besten vorgehst. Der häufigste Fehler ist, alles auf einmal zu bauen und dann nicht zu wissen, welcher Teil kaputt ist.

## Die Grundregel

**Baue die Umgebung in kleinen Schritten und teste nach jedem Schritt.** Starte mit `docker compose up -d`, prüfe mit `docker compose ps` und `docker compose logs`, und erst wenn alles läuft, kommt der nächste Service dazu.

## Empfohlene Reihenfolge

### Schritt 1: Projektordner anlegen

Lege eine Ordnerstruktur an, z. B. so:

```
monitoring/
├── compose.yaml
├── .env
├── web1/
│   ├── Dockerfile
│   └── index.html
└── web2/
    └── index.html
```

### Schritt 2: Die beiden Webserver

- Beginne mit **nur den zwei Webservern** in der `compose.yaml`.
- Einer bekommt ein eigenes Dockerfile (z. B. auf Basis von `nginx`), der andere nutzt ein fertiges Image (z. B. `nginx` oder `httpd`) mit Bind Mount für die `index.html`.
- Gib beiden vorübergehend einen Host-Port und prüfe im Browser, ob deine Startseiten erscheinen.

**Erst weitermachen, wenn beide Seiten im Browser angezeigt werden.**

### Schritt 3: Netzwerk

- Lege in der `compose.yaml` ein eigenes Netzwerk an und hänge beide Webserver hinein.
- Starte neu. Mit `docker network ls` und `docker network inspect <name>` siehst du, ob die Container im Netzwerk sind.

### Schritt 4: Datenbank

- Füge MariaDB als dritten Service hinzu. Sie braucht ein Root-Passwort, einen Datenbanknamen, einen Benutzer und ein Passwort. Die Namen der Variablen findest du auf der Seite des Images auf [hub.docker.com](https://hub.docker.com/_/mariadb).
- Lege die Werte in die `.env` und greife in der `compose.yaml` darauf zu.
- Prüfe mit `docker compose logs db`, ob die Datenbank fehlerfrei startet.

**Erst weitermachen, wenn in den Logs `ready for connections` steht.**

### Schritt 5: Uptime Kuma

- Füge Uptime Kuma hinzu, zunächst noch **ohne** Datenbank-Anbindung. Prüfe, ob das Dashboard unter Port 3001 erscheint.
- Danach: Datenbank anbinden, auf die Datenbank warten, Volumes ergänzen.

### Schritt 6: Monitore einrichten und testen

Arbeite die Funktionstests aus der Aufgabe der Reihe nach ab.

## Nützliche Befehle bei Problemen

| Befehl | Wofür |
|---|---|
| `docker compose ps` | Welche Container laufen, welche sind abgestürzt? |
| `docker compose logs <service>` | Fehlermeldungen eines Services lesen |
| `docker compose logs -f` | Logs aller Services live verfolgen |
| `docker compose config` | Zeigt die `compose.yaml` so, wie Docker sie versteht, inklusive der Werte aus `.env` |
| `docker compose down` und `up -d` | Neustart nach Änderungen |
| `docker exec -it <container> sh` | In einen Container hineinschauen |

**Tipp:** Lies Fehlermeldungen bis zum Ende. Die wichtigste Information steht oft in der letzten Zeile.
