-- Wird nur beim allerersten Start ausgeführt (leeres Datenverzeichnis).
-- Die App legt die Tabelle zusätzlich selbst an, falls sie fehlt.
CREATE TABLE IF NOT EXISTS messages (
    id      SERIAL PRIMARY KEY,
    message VARCHAR(255)
);

INSERT INTO messages (message) VALUES ('Hallo aus init.sql');
