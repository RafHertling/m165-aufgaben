# M165 Aufgaben - Dokumentation

## Aufgabe 1 - Setup

### 1.1 - ODM (Object Document Mapper)

ODM steht für "Object Document Mapper".
Ein ODM bildet Objekte einer Programmiersprache (z.B. Python-Klassen)
auf Documents in einer dokumentbasierten Datenbank (z.B. MongoDB) ab.

**Funktionen eines ODM:**
- Automatische Konvertierung zwischen Programm-Objekten und Datenbank-Documents
- Validierung von Datenstrukturen (Schema-Validierung)
- Vereinfachung von CRUD-Operationen durch objektorientierte API
- Abstraktion der Datenbankzugriffe

**Beispiele:** MongoEngine (Python), Mongoose (JavaScript), Beanie (Python async)

**Hinweis:** pymongo ist KEIN ODM, sondern ein Treiber (Driver).
Ein Driver kommuniziert direkt mit der Datenbank ohne Objekt-Mapping.

### 1.2 - Testprogramm: Verbindung zur MongoDB herstellen

Testprogramm, das eine Verbindung zur MongoDB aufbaut, einen Ping sendet
und alle vorhandenen Datenbanken auflistet.

---

## Aufgabe 4 - Connection-String

### 4.1 - Umgebungsvariable PATH auslesen

Liest die Umgebungsvariable `PATH` aus und gibt alle enthaltenen Pfade aus.

### 4.2 - Connection-String aus Umgebungsvariable

Liest den MongoDB Connection-String aus der Umgebungsvariable `MONGO_URI`.

**Umgebungsvariable setzen (PowerShell, temporär):**
```powershell
$env:MONGO_URI = "mongodb://localhost:27017/"
```

**Umgebungsvariable setzen (dauerhaft, PowerShell als Admin):**
```powershell
[Environment]::SetEnvironmentVariable("MONGO_URI", "mongodb://localhost:27017/", "User")
```

---

## Aufgabe 5 - Power Statistics

### 5.1 - Power-Klasse

Klasse zur Erfassung von CPU- und RAM-Auslastung mittels `psutil`.
Unterstützt Serialisierung (`to_dict`) und Deserialisierung (`from_dict`).

### 5.2 - Monitor

Erfasst CPU/RAM im Sekundentakt und speichert die Werte in der MongoDB-Collection `power_stats.logs`.

### 5.3 - Log-Cleanup

Löscht die ältesten Logs, wenn die Anzahl der Dokumente `MAX_LOGS` (10 000) überschreitet.

### 5.4 - Graph

Lädt die letzten 100 Logs aus der Datenbank und zeigt CPU- und RAM-Auslastung als Zeitreihen-Graph (matplotlib).

---

## Aufgabe 6 - DAO (Data Access Object)

### 6.1 - DAO Room

Implementiert das DAO-Pattern für eine `Room`-Klasse mit Insert, GetAll, Update und Delete.
Datenbank: `school.rooms`

### 6.2 - Jokes Datenbank

Implementiert das DAO-Pattern für eine `Joke`-Klasse mit Insert, GetByCategory und Delete.
Jokes können mehreren Kategorien (Liste) zugeordnet sein.
Datenbank: `jokes_db.jokes`

---

## Aufgabe 7 - GridFS / Files

### 7.1 - GridFS Fragen

**Welche Collections erstellt GridFS?**
GridFS erstellt zwei Collections: `fs.files` (Metadaten) und `fs.chunks` (Daten).

**Wie werden die Chunks mit dem File verbunden?**
Die Verbindung der Chunks wird über das Feld `files_id` hergestellt,
das auf die `_id` in `fs.files` verweist.

**Wie werden die Rohdaten gespeichert?**
Die Rohdaten werden in Base64 / Binary (BSON Binary) gespeichert.

### 7.2 - Fotoalbum

Erweitert GridFS um eine Foto-Album-Funktion mit eigener Collection `photos`.
Fotos werden mit Metadaten (`album`-Name) gespeichert und können
album-weise heruntergeladen werden.

---

## Aufgabe 8 - Polygone

### 8.1 - Daten

Liest Polygon-Koordinaten aus der MongoDB-Collection `restaurants.neighborhoods`.

### 8.2 - Einzelnes Polygon zeichnen

Zeigt eine Liste der verfügbaren Neighborhoods und zeichnet das gewählte Polygon als Bild (PIL).

### 8.3 - Alle Polygone zeichnen

Zeichnet alle Neighborhoods-Polygone in zufälligen Farben auf ein gemeinsames Bild (PIL).

---

## Aufgabe 9 - Jukebox

### 9.1 - Jukebox Management

Verwaltungsanwendung für Songs in der MongoDB-Datenbank `jukebox.songs`.

#### 9.1.1 - Song-Klasse
Datenmodell für einen Song mit den Feldern: `name`, `artist`, `album`, `genre`, `year`, `audio_id`.
Optionale Audiofiles werden über GridFS gespeichert (`audio_id` verweist auf die GridFS-ID).

#### 9.1.2 - Song hinzufügen
Erfasst Name und Interpret (Pflichtfelder) sowie optionale Felder.
Lädt optional eine Audiodatei in GridFS hoch.

#### 9.1.3 - Song ändern
Sucht einen Song und erlaubt das Ändern einzelner Felder (leere Eingabe = keine Änderung).

#### 9.1.4 - Song löschen
Löscht einen Song aus der Collection und die zugehörige Audiodatei aus GridFS.

### 9.2 - Jukebox Player

Wiedergabe-Anwendung für die Jukebox-Datenbank.

#### 9.2.1 - Suchfunktion
Suche nach Songs mit optionalen Filtern (Name, Interpret, Album, Genre).
Suche ist case-insensitive und unterstützt Teilstrings (Regex).

#### 9.2.2 - Playlist
Songs können zur Playlist hinzugefügt werden (FIFO-Queue mit `deque`).
Beim Abspielen wird die Audiodatei aus GridFS geladen und mit dem Standard-Player geöffnet.
Ist die Playlist leer, wird ein zufälliger Song abgespielt.
