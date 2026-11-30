# 🌅 Fond d'écran jour / nuit

Change automatiquement le fond d'écran selon **les vraies heures de lever et de coucher du soleil** :

- **le jour** : les images du dossier `jour` ;
- **la nuit** : les images du dossier `nuit`.

Un dossier avec une seule image donne un fond fixe ; avec plusieurs images, un diaporama aléatoire (sans répétition immédiate).

Le projet existe en deux versions :

| Version | Langage | Dossier |
|---|---|---|
| **Windows** | Python (aucune bibliothèque externe) | [`fond_ecran_jour_nuit.pyw`](fond_ecran_jour_nuit.pyw) |
| **Android** | Kotlin | [`android/`](android/) |

## ✨ Fonctionnalités

- Calcul du lever et du coucher du soleil **en local** (formules NOAA simplifiées) : pas d'internet, pas d'API.
- Gestion automatique de l'heure d'été et d'hiver (fuseau horaire du système).
- Décalage réglable pour tester ou pour basculer plus tôt ou plus tard.
- Très léger : le programme dort entre deux cycles.
- Journal de diagnostic (version Windows).
- Position du téléphone ou coordonnées manuelles, écran d'accueil et/ou de verrouillage (version Android).

---

## 🖥️ Version Windows

### Installation

1. Installe [Python 3](https://www.python.org/downloads/) en cochant **Add python.exe to PATH**.
2. Télécharge `fond_ecran_jour_nuit.pyw`.
3. Ouvre-le avec un éditeur de texte et règle la section `CONFIG` (voir plus bas).
4. Dans Windows, mets le fond d'écran sur **Image** (Paramètres > Personnalisation > Arrière-plan), et non sur « Diaporama » ou « Windows à la une ».

### Préparer les images

Le programme utilise le dossier `Images\diapo_fond_ecran`, avec deux sous-dossiers (créés automatiquement au premier lancement) :

```
Images\diapo_fond_ecran\
├── jour\   ← images du mode jour
└── nuit\   ← images du mode nuit
```

Formats acceptés : `.jpg`, `.jpeg`, `.png`, `.bmp`.

### Configuration

Les réglages sont en haut du fichier :

| Réglage | Rôle | Valeur par défaut |
|---|---|---|
| `DOSSIER_BASE` | Dossier principal, qui contient `jour` et `nuit` | `Images\diapo_fond_ecran` |
| `DOSSIER_JOUR`, `DOSSIER_NUIT` | Dossiers des deux modes | `DOSSIER_BASE\jour` et `DOSSIER_BASE\nuit` |
| `LATITUDE`, `LONGITUDE` | Ta position, pour le calcul du soleil | Vitry-le-François |
| `DECALAGE_MIN` | Décalage en minutes du lever et du coucher (`0` = heures exactes) | `0` |
| `INTERVALLE` | Secondes entre deux cycles (vérification + changement d'image) | `30` |
| `DEBUG` | Affiche les actions et écrit un journal | `True` |

### Lancement

- **Double-clic** sur le fichier : il tourne en arrière-plan, sans fenêtre.
- **Depuis un terminal** (pour voir les messages) : `python fond_ecran_jour_nuit.pyw`
- **Au démarrage de Windows** : `Win + R`, tape `shell:startup`, puis place un raccourci vers le fichier dans le dossier qui s'ouvre.
- **Pour l'arrêter** : termine le processus `pythonw.exe` dans le gestionnaire des tâches (`Ctrl + Maj + Échap`), ou `Ctrl + C` dans le terminal.

### Fonctionnement

À chaque cycle (30 s par défaut), le programme :

1. calcule s'il fait jour (entre le lever et le coucher du soleil, plus le décalage) ;
2. **jour** → applique l'image suivante du dossier `jour` ;
3. **nuit** → applique l'image suivante du dossier `nuit`.

L'ordre est aléatoire, sans répétition tant que le dossier n'est pas épuisé.

Le fond est changé via l'API Windows `SystemParametersInfo` (`SPI_SETDESKWALLPAPER`), en mode « Remplir ». Aucun droit administrateur n'est nécessaire.

### Dépannage

Si rien ne se passe, regarde le terminal ou le journal :
`%LOCALAPPDATA%\FondEcranJourNuit\journal.txt`

Il indique le mode détecté, le nombre d'images trouvées, l'image appliquée et la réponse de Windows. Causes fréquentes : dossier `jour` ou `nuit` vide, fond d'écran réglé sur « Diaporama » dans Windows, mauvais fuseau horaire.

---

## 📱 Version Android

Petite application en Kotlin (voir le dossier [`android/`](android/)) :

- choix d'un **dossier** d'images pour le jour et d'une **image** pour la nuit (sélecteur de fichiers Android) ;
- utilisation de la **position du téléphone** (sans service Google) ou de coordonnées manuelles ;
- fond d'écran d'accueil, de verrouillage, ou les deux ;
- tâche périodique avec **WorkManager** (60 minutes par défaut, 15 minutes minimum), qui survit au redémarrage du téléphone.

### Fichiers

| Fichier | Rôle |
|---|---|
| `Soleil.kt` | Calcul du lever et du coucher du soleil |
| `Fond.kt` | Réglages, position, application du fond, tâche périodique |
| `MainActivity.kt` | Interface de l'application |

### Mise en place (Android Studio)

1. Crée un projet **Empty Views Activity** nommé `FondJourNuit`, package `com.thomas.fondjournuit`, **minSdk 26**.
2. Remplace `MainActivity.kt` et ajoute `Fond.kt` et `Soleil.kt` dans le même dossier.
3. Dans `app/build.gradle.kts`, ajoute dans `dependencies` :

   ```kotlin
   implementation("androidx.work:work-runtime-ktx:2.9.1")
   implementation("androidx.documentfile:documentfile:1.0.1")
   ```

4. Dans `AndroidManifest.xml`, ajoute avant `<application>` :

   ```xml
   <uses-permission android:name="android.permission.SET_WALLPAPER" />
   <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />
   <uses-permission android:name="android.permission.ACCESS_BACKGROUND_LOCATION" />
   ```

5. Lance l'application, choisis le dossier et l'image de nuit, puis **Enregistrer et activer**.

### Réglages recommandés sur le téléphone

Dans Paramètres > Applications > FondJourNuit :

- **Localisation** : « Toujours autoriser », pour mettre la position à jour en arrière-plan (sans cela, elle n'est mise à jour que quand l'application est ouverte) ;
- **Batterie** : « Sans restriction », pour qu'Android ne retarde pas les changements.

### Limites

- Android impose **15 minutes minimum** entre deux exécutions d'une tâche périodique ; le changement peut être retardé en veille profonde ou par certains constructeurs.
- La position utilisée est la dernière connue du système.
- Mets l'image de nuit **en dehors** du dossier du diaporama, sinon elle pourrait aussi s'afficher le jour.

---

## 🔧 Comment est calculé le soleil ?

Les heures de lever et de coucher viennent des formules NOAA simplifiées (équation du temps, déclinaison solaire, angle horaire) appliquées à la latitude et à la longitude. L'écart avec les heures officielles est de l'ordre d'une ou deux minutes, ce qui est sans importance pour un fond d'écran. Aux latitudes polaires, sans lever ou coucher certains jours, le mode jour est utilisé.

## 📄 Licence

À définir. Ajoute un fichier `LICENSE` (par exemple MIT) à la racine du dépôt.
