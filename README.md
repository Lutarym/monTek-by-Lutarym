# monTek by Lutarym

**Deutsch** | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | [日本語](README.ja.md)

Home-Assistant-Integration für die elektrische monTEK-TV-Deckenhalterung. Steuert die Halterung direkt über das lokale Netzwerk (Tuya-Protokoll 3.5, TinyTuya), ohne Tuya-Cloud.

## Installation

### Über HACS

1. HACS öffnen, oben rechts das Menü, dann *Benutzerdefinierte Repositories*
2. URL `https://github.com/Lutarym/monTek-by-Lutarym` eintragen, Kategorie *Integration*
3. *monTek by Lutarym* suchen und installieren
4. Home Assistant neu starten

### Manuell

Den Ordner `custom_components/montek_tv_mount` in das eigene `config`-Verzeichnis kopieren, sodass der Pfad `config/custom_components/montek_tv_mount/manifest.json` existiert. Danach Home Assistant neu starten.

## Einrichtung

1. Der Halterung im Router eine feste IP-Adresse geben.
2. Einstellungen > Geräte & Dienste > Integration hinzufügen > **monTek by Lutarym**.
3. IP-Adresse, Geräte-ID (Device ID) und Local Key eingeben. Zur Prüfung wird nur der Status gelesen, die Halterung bewegt sich nicht.

Woher Geräte-ID und Local Key kommen, steht unter [Geräte-ID und Local Key finden](#geräte-id-und-local-key-finden). Home Assistant speichert den Key in seiner Konfiguration, also auch in Backups.

IP-Adresse und Local Key lassen sich später über „Neu konfigurieren“ ändern.

## Geräte-ID und Local Key finden

Beides steht auf der Tuya-Entwicklerplattform. Der Zugang ist kostenlos und wird nur einmal gebraucht, danach läuft die Integration ohne Cloud. Tuya ändert die Menüs gelegentlich, einzelne Namen können daher abweichen (Stand: Januar 2027).

### 1. Halterung in der App koppeln

Die Halterung muss in der App **Smart Life** oder **Tuya Smart** eingerichtet sein, und zwar mit einem richtigen Konto, nicht als Gast.

### 2. Entwicklerkonto und Projekt anlegen

1. Auf [iot.tuya.com](https://iot.tuya.com/) registrieren. Das ist ein eigenes Konto, der Login der App funktioniert hier nicht.
2. *Cloud* > *Development* > **Create Cloud Project** wählen.
3. Einen beliebigen Namen eingeben, bei *Industry* und *Development Method* jeweils **Smart Home** wählen.
4. Bei *Data Center* die Region des App-Kontos wählen, für Deutschland, Österreich und die Schweiz normalerweise **Central Europe Data Center**.
5. Die vorgeschlagenen API-Dienste bestätigen. **IoT Core** muss dabei sein.

### 3. App-Konto verknüpfen

1. Im Projekt den Reiter *Devices* öffnen, dann **Link Tuya App Account** (oder *Link App Account*) > **Add App Account**. Es erscheint ein QR-Code.
2. In der App unter *Ich* (*Me*) oben rechts den Scanner öffnen, den QR-Code scannen und bestätigen.
3. Falls danach gefragt wird, *Automatic* und *Read Only Status* wählen. Zum Auslesen reicht das.

### 4. Geräte-ID kopieren

Die Halterung steht jetzt im Reiter *Devices* in der Geräteliste, meist als „Motorized TV Solution“. Die Spalte **Device ID** enthält die Geräte-ID.

### 5. Local Key abfragen

1. *Cloud* > **API Explorer** öffnen und oben dasselbe Data Center wie im Projekt einstellen.
2. Unter *Device Management* **Query Device Details** wählen.
3. Die Geräte-ID bei `device_id` einsetzen und **Submit Request** drücken.
4. In der Antwort steht unter `result` das Feld **`local_key`**:

```json
{
  "result": {
    "id": "DEINE_GERÄTE_ID",
    "local_key": "DEIN_LOCAL_KEY"
  },
  "success": true
}
```

Den Wert ohne Anführungszeichen übernehmen. Er hat genau 16 Zeichen und kann Sonderzeichen enthalten.

**Den Local Key geheim halten.** Wer ihn kennt und im selben Netzwerk ist, kann die Halterung steuern. Er gehört nicht in Screenshots, Issues oder Foren.

### Wenn etwas nicht klappt

| Problem | Lösung |
|---|---|
| Keine Geräte in der Liste | Meist das falsche Data Center. Im Projekt ein anderes hinzufügen, zum Beispiel *Western Europe*, und das App-Konto neu verknüpfen. |
| QR-Code lässt sich nicht scannen | Seite neu laden. Browser-Erweiterungen für dunkle Darstellung ausschalten. |
| `No permissions` oder Abo abgelaufen | Der kostenlose Test von *IoT Core* ist zeitlich begrenzt. Unter *Cloud* > *Cloud Services* > *IoT Core* **Extend Trial Period** beantragen. Die eingerichtete Integration läuft auch ohne Verlängerung weiter. |
| Integration meldet später einen falschen Key | Beim erneuten Koppeln in der App entsteht ein neuer Local Key. Schritt 5 wiederholen und den neuen Key in Home Assistant eintragen. |

## Bedienelemente

| Taste | DP | Wert |
|---|---|---|
| Hoch | 101 | `move_up` |
| Runter | 101 | `move_down` |
| Stopp | 101 | `move_stop` |
| Standardposition | 101 | `move_default` |
| Mittelposition | 103 | `recall_home` |
| Speicherposition 1–3 aufrufen | 103 | `recall1`–`recall3` |
| Speicherposition 1–3 speichern | 103 | `mem1`–`mem3` |

**Hinweis:** Ob „Standardposition“ funktioniert, kann vom Modell abhängen. An einer Halterung mit der Kennung `P:PLB-M07 T:2025.06` hat die Taste keine Bewegung ausgelöst, alle anderen Tasten funktionieren dort.

Dazu kommen zwei Diagnosesensoren für Fehler 1 und Fehler 2 (DP 105).

**Memory benutzen:** Halterung an die gewünschte Stelle fahren, „Stopp“ drücken, dann „Speicherposition 1 speichern“. Das überschreibt den Speicherplatz ohne Rückfrage. Die Speichern-Tasten stehen deshalb auf der Geräteseite unter „Konfiguration“ und nicht im automatischen Dashboard.

## Verhalten

- Beim Start, Neuladen und Abfragen wird nur gelesen. Ein Befehl geht nur beim Drücken einer Taste hinaus.
- „Hoch“ und „Runter“ fahren, bis „Stopp“ gedrückt wird oder die Halterung selbst anhält.
- Bewegungs- und Speicherbefehle werden genau einmal gesendet. Fehlt die Bestätigung, erscheint eine Fehlermeldung statt einer zweiten Fahrt.
- „Stopp“ sendet `move_stop`, nie `cancel`, und wird bei fehlender Bestätigung bis zu dreimal gesendet. Die Taste bleibt auch nach einer fehlgeschlagenen Abfrage bedienbar. Ohne Netzwerkverbindung kann sie nicht stoppen: Fernbedienung bereithalten.
- Der Status wird alle 30 Sekunden gelesen. Ist die Halterung nicht erreichbar, sind die übrigen Tasten „nicht verfügbar“, bis sie wieder antwortet.
- Position, Endlagen und Fahrzustand werden nicht angezeigt, weil die Halterung sie bisher nicht meldet.
