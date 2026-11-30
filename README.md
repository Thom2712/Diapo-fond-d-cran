# Fond d'écran jour / nuit

Programme Windows qui change automatiquement le fond d'écran selon les heures réelles de lever et de coucher du soleil : un dossier d'images pour le jour, un autre pour la nuit.

## Fonctionnalités

- Bascule jour / nuit calculée localement à partir de la position géographique, sans connexion internet ni API externe.
- Un dossier d'images par mode : une seule image donne un fond fixe, plusieurs images donnent un diaporama aléatoire, sans répétition immédiate.
- Changement d'image à intervalle régulier (30 secondes par défaut).
- Prise en charge automatique de l'heure d'été et de l'heure d'hiver (fuseau horaire du système).
- Décalage réglable des heures de bascule.
- Aucune dépendance externe : bibliothèque standard Python uniquement.
- Journal de diagnostic optionnel.

## Prérequis

- Windows 10 ou 11
- Python 3.8 ou supérieur, ajouté au `PATH`

## Installation

1. Télécharger `fond_ecran_jour_nuit.pyw`.
2. Dans Windows, régler l'arrière-plan sur **Image** (Paramètres > Personnalisation > Arrière-plan). Les modes « Diaporama » et « Windows à la une » peuvent remplacer le fond appliqué par le programme.
3. Renseigner la latitude et la longitude dans la section `CONFIG` du fichier (voir [Configuration](#configuration)).
4. Placer un raccourci vers le fichier dans le dossier ouvert par la commande `shell:startup` (`Win + R`)
5. Lancer le programme (voir [Utilisation](#utilisation)).

## Organisation des images

Le programme utilise le dossier `Images\diapo_fond_ecran`, qui contient deux sous-dossiers créés automatiquement au premier lancement :

```
Images\diapo_fond_ecran\
├── jour\    images utilisées en mode jour
└── nuit\    images utilisées en mode nuit
```

Formats acceptés : `.jpg`, `.jpeg`, `.png`, `.bmp`.

## Configuration

Les réglages se trouvent dans la section `CONFIG`, en haut du fichier.

| Paramètre | Description | Valeur par défaut |
|---|---|---|
| `DOSSIER_BASE` | Dossier principal contenant `jour` et `nuit` | `Images\diapo_fond_ecran` |
| `DOSSIER_JOUR`, `DOSSIER_NUIT` | Dossiers d'images de chaque mode | `DOSSIER_BASE\jour` et `DOSSIER_BASE\nuit` |
| `LATITUDE`, `LONGITUDE` | Position utilisée pour le calcul du soleil (degrés décimaux) | Paris (48.86, 2.35) |
| `DECALAGE_MIN` | Décalage, en minutes, appliqué au lever et au coucher. `30` retarde chaque bascule de 30 minutes. | `0` |
| `INTERVALLE` | Durée d'un cycle en secondes : vérification du mode et changement d'image | `30` |
| `DEBUG` | Affiche les actions du programme et écrit un journal | `False` |

## Utilisation

- **Lancement** : double-clic sur le fichier. L'extension `.pyw` exécute le programme en arrière-plan, sans fenêtre.
- **Lancement avec affichage des messages** : `python fond_ecran_jour_nuit.pyw` depuis un terminal.
- **Démarrage automatique** : placer un raccourci vers le fichier dans le dossier ouvert par la commande `shell:startup` (`Win + R`).
- **Arrêt** : terminer le processus `pythonw.exe` dans le gestionnaire des tâches, ou `Ctrl + C` si le programme a été lancé depuis un terminal.

Aucun droit administrateur n'est nécessaire.

## Fonctionnement

À chaque cycle, le programme :

1. détermine s'il fait jour, c'est-à-dire si l'heure courante se situe entre le lever et le coucher du soleil, décalage éventuel compris ;
2. applique l'image suivante du dossier `jour` s'il fait jour, du dossier `nuit` sinon ;
3. attend la fin du cycle, avec une cadence régulière.

Les images sont parcourues dans un ordre aléatoire. Une même image n'est pas affichée deux fois de suite lorsque le dossier en contient plusieurs. Le fond est modifié par l'appel à l'API Windows `SystemParametersInfo` (`SPI_SETDESKWALLPAPER`), avec le style d'affichage « Remplir ».

### Calcul du lever et du coucher du soleil

Les heures sont obtenues avec les formules simplifiées de la NOAA (équation du temps, déclinaison solaire, angle horaire) appliquées à la latitude et à la longitude configurées, puis converties dans le fuseau horaire du système. L'écart avec les heures officielles est de l'ordre d'une à deux minutes. Aux latitudes où le soleil ne se lève ou ne se couche pas certains jours, le mode jour est utilisé.

## Dépannage

Lorsque `DEBUG` est activé, les actions du programme sont affichées dans le terminal et enregistrées dans :

```
%LOCALAPPDATA%\FondEcranJourNuit\journal.txt
```

Le journal indique le mode détecté, le nombre d'images trouvées dans chaque dossier, l'image appliquée et la réponse de Windows.

| Symptôme | Cause probable |
|---|---|
| Le fond ne change pas | Dossier `jour` ou `nuit` vide, ou arrière-plan Windows réglé sur « Diaporama » ou « Windows à la une » |
| Bascule jour / nuit à une heure inattendue | Fuseau horaire du système incorrect, coordonnées erronées ou `DECALAGE_MIN` non nul |
| Aucun message affiché | Comportement normal avec un lancement par double-clic : consulter le journal |
