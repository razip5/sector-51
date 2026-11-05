"""
Startpunkt von "Sector 51".

Starten mit:  python main.py
"""
import sys


def enable_sharp_pixels_on_windows():
    """Verhindert unscharfe Pixel unter Windows.

    Bei Windows-Skalierung (z. B. 150 %) würde Windows das Fenster sonst selbst
    vergrößern und dabei weichzeichnen. Mit "DPI-Awareness" bleibt der
    Pixel-Look scharf.
    """
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass  # ältere Windows-Versionen: einfach ignorieren


def main():
    """Erstellt das Spiel-Objekt und startet die Hauptschleife."""
    enable_sharp_pixels_on_windows()
    from game import Game  # erst hier importieren (nach der DPI-Einstellung)
    Game().run()


if __name__ == "__main__":
    main()
