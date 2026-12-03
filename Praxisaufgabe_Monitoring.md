# Praxisprojekt: Aufbau einer Monitoring-Umgebung

## 1. Ausgangssituation

Ein Unternehmen betreibt mehrere interne Webdienste. Um deren Verfügbarkeit im Blick zu behalten, soll eine zentrale Monitoring-Umgebung eingerichtet werden.

Du erhältst den Auftrag, eine solche Umgebung mit Docker aufzubauen. Als Monitoring-Software kommt **Uptime Kuma** zum Einsatz.

Die Umgebung soll mehrere Webserver überwachen und über ein zentrales Dashboard deren Erreichbarkeit anzeigen.

Ziel ist eine vollständig containerisierte Infrastruktur, die mit Docker Compose verwaltet werden kann.

## 2. Rahmenbedingungen

| | |
|---|---|
| **Sozialform** | Gruppenarbeit zu zweit oder zu dritt |
| **Bearbeitungszeit** | Grundanforderungen ca. 3 Stunden, Erweiterungsaufgaben für schnelle Gruppen |
| **Abgabe** | Projektordner mit `compose.yaml`, `.env.example`, Dockerfile(s), HTML-Dateien und ggf. Proxy-Konfiguration |
| **Präsentation** | Am Ende stellt jede Gruppe ihre Umgebung in ca. 5 Minuten vor und führt die Funktionstests live vor |

## 3. Grundanforderungen

### A. Webserver bereitstellen

- Stelle mindestens zwei Webserver mithilfe vorhandener Docker Images bereit.
- Erstelle für mindestens einen Webserver ein eigenes Dockerfile.
- Integriere eine eigene HTML-Startseite in den Webserver.
- Die Webserver müssen für Uptime Kuma intern erreichbar sein. Zum Testen im Browser darfst du zusätzlich Host-Ports freigeben.

### B. Monitoring einrichten

- Stelle Uptime Kuma in einem separaten Container bereit. Verwende dafür das Image `louislam/uptime-kuma:2`.
- Das Monitoring-Dashboard soll über den Browser erreichbar sein (Container-Port 3001).
- Beide Webserver sollen über das Dashboard überwacht werden.

### C. Docker Volumes und Persistenz

- Uptime Kuma soll eine separate MariaDB-Datenbank zur Speicherung seiner Monitoring-Daten verwenden.
- Uptime Kuma soll erst starten, wenn die Datenbank **bereit** ist, nicht nur, wenn ihr Container gestartet wurde.
- Stelle sicher, dass die Monitoring-Einträge nach dem Entfernen und Neuerstellen der Container erhalten bleiben.
- Zugangsdaten für die Datenbank gehören nicht direkt in die `compose.yaml`, sondern in eine `.env`-Datei.

### D. Docker Netzwerke

- Erstelle ein eigenes Docker-Netzwerk für die beteiligten Services.
- Stelle sicher, dass Uptime Kuma die Webserver über dieses Netzwerk erreicht.

### E. Docker Compose

- Die gesamte Umgebung soll mit einem einzigen Befehl gestartet und gestoppt werden können.

## 4. Hinweise

- **Datenbank anbinden:** Uptime Kuma wird ab Version 2 über Umgebungsvariablen mit einer externen MariaDB verbunden. Welche Variablen das sind, findest du im [Wiki von Uptime Kuma](https://github.com/louislam/uptime-kuma/wiki/Environment-Variables). Suche nach `UPTIME_KUMA_DB_`.
- **Warten auf die Datenbank:** Ein einfaches `depends_on` wartet nur auf den Start des Containers. Recherchiere, wie du in Docker Compose mit einem `healthcheck` und `condition: service_healthy` auf eine bereite Datenbank wartest. Das MariaDB-Image bringt dafür das Skript `healthcheck.sh` mit.
- **Persistenz:** Überlege, welche Verzeichnisse von welchen Containern du in Volumes legen musst.
- **Webserver im Dashboard eintragen:** Aus Sicht von Uptime Kuma bedeutet `localhost` der Uptime-Kuma-Container selbst. Wie erreichst du die Webserver im gemeinsamen Netzwerk?
- **Erster Start:** MariaDB braucht beim ersten Start einige Sekunden zur Einrichtung. Verfolge den Start mit `docker compose logs -f`.

## 5. Funktionstests

Überprüfe deine Umgebung anhand folgender Szenarien:

1. Starte die gesamte Infrastruktur mit Docker Compose.
2. Öffne das Monitoring-Dashboard und lege ein Admin-Konto an.
3. Richte für beide Webserver einen Monitor ein und überprüfe, ob beide als erreichbar angezeigt werden.
4. Stoppe einen der Webserver-Container.
5. Beobachte, wie Uptime Kuma den Ausfall erkennt.
6. Starte den Webserver erneut und überprüfe die Wiederherstellung.
7. Entferne alle Container mit `docker compose down` (**ohne** `-v`) und erstelle sie mit `docker compose up -d` neu.
8. Überprüfe, ob Admin-Konto und Monitore weiterhin vorhanden sind.

---

## 6. Erweiterungsaufgabe 1: Reverse Proxy mit HTTPS

Das Unternehmen möchte das Monitoring-Dashboard sicher über HTTPS bereitstellen.

Erweitere deine Docker-Infrastruktur um einen Reverse Proxy.

**Anforderungen:**

- Integriere einen zusätzlichen nginx-Service als Reverse Proxy.
- Erzeuge ein selbstsigniertes TLS-Zertifikat mit privatem Schlüssel und stelle beides dem Proxy bereit.
- Konfiguriere den Reverse Proxy so, dass Anfragen über HTTPS an Uptime Kuma weitergeleitet werden.
- Das Dashboard soll ausschließlich über den Reverse Proxy erreichbar sein. Der direkte Zugriff auf Port 3001 über den Host soll nicht mehr möglich sein.
- HTTP-Anfragen sollen auf HTTPS umgeleitet werden.

**Hinweise:**

- Unter Windows ist kein `openssl` installiert. Du kannst das Zertifikat aber in einem Container erzeugen, z. B. mit dem Image `alpine/openssl`.
- Uptime Kuma nutzt **WebSockets**. Recherchiere, welche zusätzlichen Header nginx dafür weiterleiten muss.
- Bei einem selbstsignierten Zertifikat zeigt der Browser eine Sicherheitswarnung. Das ist in dieser Übung in Ordnung.
- Falls die Ports 80 oder 443 auf deinem Rechner belegt sind, nutze z. B. 8080 und 8443.

## 7. Erweiterungsaufgabe 2: Eigene Registry

Das Unternehmen möchte selbst gebaute Images zentral ablegen, damit sie auf anderen Servern ohne Quellcode bereitgestellt werden können.

**Anforderungen:**

- Starte eine eigene Registry mit dem Image `registry:3` auf Port 5000. Lege sie in einem eigenen Compose-Projekt an, damit sie unabhängig von der Monitoring-Umgebung läuft.
- Versieh das Image deines selbst gebauten Webservers mit einem Tag für diese Registry (z. B. `localhost:5000/webserver:1.0`) und lade es hoch.
- Ändere deine `compose.yaml` so, dass der Webserver nicht mehr gebaut, sondern aus deiner Registry geladen wird.
- Lösche das lokale Image und prüfe, ob `docker compose up -d` es aus deiner Registry holt.

**Fragen:**

- Welchen Vorteil hat es, Images aus einer Registry zu laden statt sie auf jedem Server neu zu bauen?
- Warum ist es sinnvoll, eine feste Versionsnummer statt `latest` als Tag zu verwenden?
