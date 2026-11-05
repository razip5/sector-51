"""
Spielfortschritt (GameData), Speichern/Laden als JSON und Einstellungen.

Gespeichert wird nur das Nötigste:
- in welchem Level man ist,
- welche Flags gesetzt sind (z. B. "Tür offen", "Kiste geleert"),
- was im Inventar ist,
- der letzte Checkpoint,
- die Journal-Einträge (gefundene Hinweise).
Aus den Flags baut sich das Level beim Laden selbst wieder richtig auf.

Speicherstand-Versionen:
    1 – Prototyp (2 Level, ohne Journal)
    2 – 4 Level, mit Journal
Alte Stände werden beim Laden automatisch umgewandelt (Migration). Unbekannte
oder kaputte Einträge werden aussortiert, damit das Spiel nie abstürzt.
"""
import json
import os

from inventory import Inventory
from items import ITEMS
from settings import LEVEL_FILES, OPTIONS_FILE, SAVE_FILE

SAVE_VERSION = 2


class GameData:
    """Alles, was zum aktuellen Spielfortschritt gehört."""

    def __init__(self):
        self.reset()

    def reset(self):
        """Setzt den Fortschritt für ein neues Spiel zurück."""
        self.level_index = 0
        self.flags = set()
        self.inventory = Inventory()
        self.checkpoint = None   # ID des letzten Checkpoints im aktuellen Level
        self.journal = []        # Liste von {"id", "title", "text", "level"}

    # Flags ------------------------------------------------------------------
    def has_flag(self, flag):
        return flag in self.flags

    def set_flag(self, flag):
        self.flags.add(flag)

    # Journal ----------------------------------------------------------------
    def add_journal(self, entry_id, title, text):
        """Neuer Hinweis im Journal. Gibt False zurück, wenn er schon drinsteht."""
        if any(entry["id"] == entry_id for entry in self.journal):
            return False
        self.journal.append({"id": entry_id, "title": title, "text": text,
                             "level": self.level_index + 1})
        return True

    # Umwandlung für JSON ----------------------------------------------------
    def to_dict(self):
        return {
            "version": SAVE_VERSION,
            "level_index": self.level_index,
            "flags": sorted(self.flags),
            "inventory": list(self.inventory.items),
            "checkpoint": self.checkpoint,
            "journal": self.journal,
        }

    @classmethod
    def from_dict(cls, values):
        """Baut GameData aus einem (evtl. alten) Speicherstand."""
        values = migrate(values)
        data = cls()
        data.level_index = max(0, min(int(values.get("level_index", 0)), len(LEVEL_FILES)))
        data.flags = {f for f in values.get("flags", []) if isinstance(f, str)}
        data.inventory = Inventory([i for i in values.get("inventory", []) if i in ITEMS])
        checkpoint = values.get("checkpoint")
        data.checkpoint = checkpoint if isinstance(checkpoint, str) else None
        data.journal = [e for e in values.get("journal", [])
                        if isinstance(e, dict) and {"id", "title", "text"} <= e.keys()]
        return data


def migrate(values):
    """Wandelt alte Speicherstände in das aktuelle Format um."""
    version = values.get("version", 1)
    if version < 2:
        # Version 1 hatte noch kein Journal. Die Level 1 und 2 wurden umgebaut,
        # deshalb startet man sicherheitshalber am Levelanfang (Checkpoint weg).
        values = dict(values)
        values["journal"] = []
        values["checkpoint"] = None
        values["version"] = 2
    return values


def save_game(data, path=SAVE_FILE):
    """Schreibt den Spielstand in eine JSON-Datei. Gibt True bei Erfolg zurück."""
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data.to_dict(), file, indent=2, ensure_ascii=False)
        return True
    except OSError as error:
        print("Speichern fehlgeschlagen:", error)
        return False


def load_game(path=SAVE_FILE):
    """Lädt einen Spielstand. Gibt None zurück, wenn es keinen (gültigen) gibt."""
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as file:
            values = json.load(file)
        if not isinstance(values, dict):
            return None
        return GameData.from_dict(values)
    except (OSError, ValueError, TypeError) as error:
        print("Spielstand konnte nicht geladen werden:", error)
        return None


def save_exists(path=SAVE_FILE):
    return os.path.exists(path)


# ---------------------------------------------------------------------------
# Einstellungen (Lautstärke) – getrennt vom Spielstand
# ---------------------------------------------------------------------------
def load_options(path=OPTIONS_FILE):
    try:
        with open(path, "r", encoding="utf-8") as file:
            values = json.load(file)
        return values if isinstance(values, dict) else {}
    except (OSError, ValueError):
        return {}


def save_options(options, path=OPTIONS_FILE):
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(options, file, indent=2)
    except OSError as error:
        print("Einstellungen konnten nicht gespeichert werden:", error)
