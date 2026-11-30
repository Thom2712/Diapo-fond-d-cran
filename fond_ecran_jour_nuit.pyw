"""
Fond d'écran Windows : un dossier d'images pour le jour, un autre pour la nuit.
(un dossier avec une seule image = fond fixe, avec plusieurs = diaporama)
Le jour/la nuit suit les vraies heures de lever et coucher du soleil
(calculées localement, sans internet).
Extension .pyw = tourne en arrière-plan, sans fenêtre noire.
"""
import ctypes
import math
import os
import random
import time
import winreg
from datetime import datetime, timedelta, timezone
from pathlib import Path

def dossier_images():
    """Dossier « Images » de l'utilisateur (même si OneDrive l'a déplacé)."""
    try:
        tampon = ctypes.create_unicode_buffer(260)
        ctypes.windll.shell32.SHGetFolderPathW(None, 39, None, 0, tampon)  # 39 = Mes images
        if tampon.value:
            return Path(tampon.value)
    except Exception:
        pass
    return Path.home() / "Pictures"


# ====================== CONFIG ======================
# Dossier principal : ...\Images\diapo_fond_ecran
# Il contient deux sous-dossiers, créés automatiquement au lancement :
#   jour\  -> images du mode jour
#   nuit\  -> images du mode nuit
# Une seule image dans un dossier = fond fixe ; plusieurs = diaporama aléatoire.
DOSSIER_BASE = dossier_images() / "diapo_fond_ecran"
DOSSIER_JOUR = str(DOSSIER_BASE / "jour")
DOSSIER_NUIT = str(DOSSIER_BASE / "nuit")

# Position (ici : Paris). Mets la tienne pour des heures de soleil précises.
LATITUDE = 48.86
LONGITUDE = 2.35

# Décalage en minutes : +30 = le mode jour démarre 30 min après le lever
# et la nuit 30 min après le coucher. Mets 0 pour les heures exactes.
DECALAGE_MIN = 600

# Toutes les INTERVALLE secondes : le programme vérifie s'il fait jour,
# puis applique l'image suivante du dossier jour ou du dossier nuit.
INTERVALLE = 30

# --- Diagnostic ---
DEBUG = True         # affiche ce que fait le programme + écrit un journal
                     # (journal.txt dans %LOCALAPPDATA%\FondEcranJourNuit)
# ====================================================

EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}
SPI_SETDESKWALLPAPER = 20
SPIF_UPDATEINIFILE = 0x01
SPIF_SENDCHANGE = 0x02

CACHE = Path(os.environ.get("LOCALAPPDATA", ".")) / "FondEcranJourNuit"


def log(message):
    """Affiche et enregistre un message (si DEBUG est activé)."""
    if not DEBUG:
        return
    ligne = f"{datetime.now():%Y-%m-%d %H:%M:%S}  {message}"
    print(ligne, flush=True)
    try:
        CACHE.mkdir(parents=True, exist_ok=True)
        with open(CACHE / "journal.txt", "a", encoding="utf-8") as f:
            f.write(ligne + "\n")
    except Exception:
        pass


# ---------- Lever / coucher du soleil ----------
def lever_coucher(jour, lat, lon):
    """Renvoie (lever, coucher) en heure locale pour une date donnée
    (formules NOAA simplifiées). Renvoie None si pas de lever/coucher."""
    n = jour.timetuple().tm_yday
    g = 2 * math.pi / 365 * (n - 1)
    eqtime = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                       - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    decl = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g)
            - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g)
            - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    latr = math.radians(lat)
    cos_ha = (math.cos(math.radians(90.833)) / (math.cos(latr) * math.cos(decl))
              - math.tan(latr) * math.tan(decl))
    if not -1 <= cos_ha <= 1:
        return None  # soleil de minuit / nuit polaire
    ha = math.degrees(math.acos(cos_ha))
    minuit_utc = datetime(jour.year, jour.month, jour.day, tzinfo=timezone.utc)
    lever = minuit_utc + timedelta(minutes=720 - 4 * (lon + ha) - eqtime)
    coucher = minuit_utc + timedelta(minutes=720 - 4 * (lon - ha) - eqtime)
    return lever.astimezone(), coucher.astimezone()  # heure locale du PC


def est_jour():
    maintenant = datetime.now().astimezone()
    soleil = lever_coucher(maintenant.date(), LATITUDE, LONGITUDE)
    if soleil is None:
        return True
    lever, coucher = soleil
    decalage = timedelta(minutes=DECALAGE_MIN)
    return lever + decalage <= maintenant < coucher + decalage


# ---------- Fond d'écran ----------
def appliquer_fond(chemin):
    """Change le fond d'écran (en mode 'Remplir')."""
    chemin = str(Path(chemin).resolve())
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop",
                        0, winreg.KEY_SET_VALUE) as cle:
        winreg.SetValueEx(cle, "WallpaperStyle", 0, winreg.REG_SZ, "10")  # remplir
        winreg.SetValueEx(cle, "TileWallpaper", 0, winreg.REG_SZ, "0")
    ok = ctypes.windll.user32.SystemParametersInfoW(
        SPI_SETDESKWALLPAPER, 0, chemin,
        SPIF_UPDATEINIFILE | SPIF_SENDCHANGE)
    log(f"Fond appliqué : {chemin} (Windows répond : {'OK' if ok else 'ÉCHEC'})")


def lister_images(dossier):
    """Images (jpg, png, bmp) d'un dossier."""
    dossier = Path(dossier)
    if not dossier.is_dir():
        return []
    return [p for p in dossier.iterdir() if p.suffix.lower() in EXTENSIONS]


def main():
    dossiers = {"jour": DOSSIER_JOUR, "nuit": DOSSIER_NUIT}
    for d in dossiers.values():   # crée les dossiers s'ils n'existent pas
        Path(d).mkdir(parents=True, exist_ok=True)
    log(f"Démarrage. Jour : {DOSSIER_JOUR} | Nuit : {DOSSIER_NUIT}. Cycle : {INTERVALLE} s")

    mode_precedent = None
    files = {"jour": [], "nuit": []}     # images restantes à afficher, par mode
    compte_logue = {}                    # évite de répéter le même message
    derniere = None
    prochain = time.monotonic()

    while True:
        mode = "jour" if est_jour() else "nuit"
        if mode != mode_precedent:
            log(f"Mode actuel : {mode}")

        if not files[mode]:
            images = lister_images(dossiers[mode])
            if compte_logue.get(mode) != len(images):
                compte_logue[mode] = len(images)
                log(f"{len(images)} image(s) trouvée(s) dans {dossiers[mode]}")
            random.shuffle(images)  # aléatoire, sans répétition
            if len(images) > 1 and images[-1] == derniere:
                images[0], images[-1] = images[-1], images[0]  # pas deux fois la même de suite
            files[mode] = images

        if files[mode]:
            derniere = files[mode].pop()
            appliquer_fond(derniere)

        mode_precedent = mode
        # Cadence régulière : on se réveille pile INTERVALLE secondes après le début du cycle
        prochain += INTERVALLE
        maintenant = time.monotonic()
        if prochain < maintenant:
            prochain = maintenant
        time.sleep(prochain - maintenant)


if __name__ == "__main__":
    main()
