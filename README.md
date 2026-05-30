# Golf Friends MVP

Eine Streamlit-App fuer den Bochumer Golfclub: Freunde sehen, wer aktuell am Platz ist, wo freigegebene Live-Standorte auf der Karte liegen und wer demnaechst eine Runde plant.

## Funktionen im MVP

- Live-Karte fuer den Bochumer Golfclub.
- Freunde werden auf der Karte angezeigt, wenn ein freigegebener Standortstatus vorhanden ist.
- Kleine Kalenderfunktion: Nutzer koennen eintragen, wann sie am Platz sein werden.
- Freundesliste mit aktuellem Status.
- Daten werden lokal gespeichert:
  - `data/users.json`
  - `data/presence.json`
  - `data/planned_visits.json`

## Wichtiger Hinweis zur Automatik

Die Zielidee ist wie `Wo ist?`, aber nur fuer den Golfplatz: Man oeffnet die App, um zu sehen, wer aktuell dort ist. Fuer eine echte automatische Standortaktualisierung im Hintergrund braucht es spaeter eine Mobile-App oder PWA mit Hintergrund-Geofencing und ausdruecklicher Standortfreigabe.

Streamlit im Browser kann diese Hintergrundfunktion nicht zuverlaessig leisten. Der aktuelle MVP bildet deshalb die Anzeige, Karte, Datenstruktur und Planung ab.

## Lokal starten

1. Virtuelle Umgebung erstellen und aktivieren:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Abhaengigkeiten installieren:

```powershell
pip install -r requirements.txt
```

3. App starten:

```powershell
streamlit run app/streamlit_app.py
```

## Projektstruktur

```text
app/
  streamlit_app.py        # Streamlit-Oberflaeche
src/
  golf_friends/
    config.py             # zentrale Pfade und Golfplatzdaten
    course_layout.py      # optionaler schematischer Bahn-Layer
    friend_views.py       # Anzeige-View fuer Freundesstatus
    geofencing.py         # Distanzberechnung und Radius-Pruefung
    models.py             # Kompatibilitaets-Exports der Kernmodelle
    repositories.py       # generische JSON-Repository-Basis
    services.py           # Fachlogik fuer Nutzer und Live-Status
    status.py             # Presence- und Standortstatusmodelle
    storage.py            # lokale JSON-Speicherung fuer Nutzer/Presence
    users.py              # Nutzermodell
    visits.py             # Kalender-/Planungslogik
data/
  .gitkeep                # Platzhalter fuer lokale Daten
```

## Datenmodell

Der Kern ist fuer spaeteres Login und Backend getrennt:

- `User`: Nutzerprofil mit Anzeigename
- `Presence`: aktueller Golfplatzstatus und optionale Standortfreigabe
- `LocationSnapshot`: letzter freigegebener Standortpunkt
- `PlannedVisit`: geplanter Besuch mit Datum und Zeitfenster

Alte lokale `data/friends.json`-Daten werden beim Start automatisch in `users.json` und `presence.json` uebernommen.

## Naechste Ausbaustufen

- echtes Login und Nutzerkonten
- Mobile-App oder PWA fuer Hintergrund-Geofencing
- explizite Standortfreigabe dauerhaft verwalten
- echte Datenbank fuer Render, z. B. PostgreSQL
- exakte Bahn-/Gruen-Koordinaten statt schematischem Layer
