# 🏰 Adventure — Un jeu d'aventure en 2D

[//]: # (For people reading the source of this file: morisinc.net is the personal website of one of the contributors of this project. cdn.morisinc.net is the CDN of the website, hosted on GitHub Pages and proxied through Cloudflare. I didn't put the png in the repo because it's gonna bloat it, and usually people when they pull the repo they still have their internet connection turned on so they can see the screenshot. ⚠️WARNING: The name of the contributor is printed on the website's HERO page, so for anonymity reasons I didn't use <my_name>.github.io but a proxy domain for that. With the name "morisinc.net", there's absolutely no way to get the real name of the contributor.)
<img alt="capture d'écran du jeu" src="https://cdn.morisinc.net/Screenshot%202026-05-29%20at%2016.04.46.png" width="600">

**Adventure** est un petit jeu d'aventure en 2D, vu de dessus (top-down), développé en Python avec la bibliothèque [`arcade`](https://api.arcade.academy/).  
Vous incarnez un aventurier qui explore des maps remplies d'ennemis, de cristaux magiques, d'interrupteurs, de portails… et surtout de trous dans lesquels il ne faut pas tomber.

> Projet réalisé dans le cadre du cours *Développement Logiciel* (BA2) à l'EPFL.

---

## ✨ Fonctionnalités

- **Déplacement** — Le joueur se déplace dans les 4 directions avec les touches fléchées.
- **Armes** — Deux armes à votre disposition : un **boomerang** qui revient après avoir parcouru une certaine distance, et une **épée** pour un combat rapproché. La touche `D` utilise l'arme active, `R` change d'arme.
- **Ennemis** — Trois types d'ennemis avec des comportements distincts :
  - **Spinner** 🌀 — tourne sur place et rebondit entre les murs.
  - **Bat** 🦇 — vole en cercle, change de direction aléatoirement.
  - **Slime** 🟢 — vous traque en utilisant un algorithme de pathfinding (A\* sur un navmesh) !
- **Cristaux** 💎 — Quatre couleurs, quatre effets différents :
  - 🟢 **Vert** — tue les ennemis alentour.
  - 🟡 **Jaune** — ralentit les ennemis.
  - 🔵 **Bleu** — téléporte le joueur.
  - 🔴 **Rouge** — rend le joueur invincible (mode fantôme).
- **Interrupteurs & Portails** — Activez des interrupteurs pour ouvrir des portails. Les conditions d'ouverture peuvent être combinées avec `and`, `or` et `not`.
- **Map infinie** 🌍 — Le monde est généré par *chunks* (comme Minecraft, mais en 2D). Plus vous explorez, plus la carte s'étend.
- **Système de score** — Chaque cristal collecté augmente votre score.
- **Mini-carte** — Une mini-carte en bas à droite montre les chunks chargés, simulés, et ceux en mémoire.

---

## 🎮 Comment jouer ?

### 1. Installer les dépendances

Ce projet utilise **uv** (gestionnaire de paquets Python ultra-rapide).  
Si vous ne l'avez pas encore :

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Ensuite, dans le dossier du projet :

```bash
cd Software\ Development/
uv sync
```

Cela installe toutes les dépendances listées dans `pyproject.toml` (dont `arcade`, `networkx`, `pyyaml`).

### 2. Lancer le jeu

**Avec une map prédéfinie :**

```bash
uv run python main.py maps/map1.txt
```

ou

```bash
uv run python main.py maps/map2.txt
```

**En mode infini (map générée procéduralement) :**

```bash
uv run python main.py
```

Sans argument, le jeu génère un monde infini par chunks de 16×16 tuiles, avec une seed fixe (`42`).

### 3. Les commandes

| Touche          | Action                              |
|-----------------|-------------------------------------|
| ← → ↑ ↓        | Déplacement                         |
| `D`             | Utiliser l'arme active              |
| `R`             | Changer d'arme                      |
| `C`             | Afficher / masquer les bordures de chunks |
| `Q`             | Quitter le jeu                      |
| `Espace` / `Échap` | Recommencer la partie            |

---

## 🧭 Exemples concrets

### Exemple 1 : Explorer une petite map

```bash
uv run python main.py maps/map1.txt
```

Vous apparaissez en bas au centre. Dans cette map vous trouverez :
- Des cristaux à collecter 🟢🟡🔵🔴
- Un spinner horizontal (`s`) qui fait des allers-retours
- Des spinners verticaux (`S`)
- Une chauve-souris (`b`) qui vole en cercle
- Des trous (`O`) — contournez-les ou… bon voyage
- Des interrupteurs (`^` et `v`) à activer avec l'épée ou le boomerang
- Des portails (`|`) qui s'ouvrent selon l'état des interrupteurs

**Astuce** : l'épée a une portée très courte, utilisez le boomerang (appuyez sur `R` pour le sélectionner, puis `D` pour tirer) pour attaquer à distance ou activer des interrupteurs éloignés.

### Exemple 2 : Le mode infini

```bash
uv run python main.py
```

Le jeu génère un monde qui s'étend au fur et à mesure de votre exploration (rayon de génération : 1 chunk autour du joueur). Utilisez la mini-carte en bas à droite pour voir les chunks chargés :
- 🟩 **Vert** — chunks actuellement simulés (avec des ennemis)
- 🟦 **Bleu** — chunks dans la distance de simulation
- ⬜ **Blanc** — chunks en mémoire mais non simulés

### Exemple 3 : Créer votre propre map

Créez un fichier `maps/mon-aventure.txt` :

```
width: 20
height: 10
switches:
  - id: porte_finale
    x: 3
    y: 5
gates:
  - x: 10
    y: 7
    open_if:
      switch_is_on: porte_finale
---
xxxxxxxxxxxxxxxxxxxx
x  *       O      Sx
x                  x
x     s    |       x
x         xxx      x
x  ^              sx
x                  x
x   P     b        x
x   *       *      x
xxxxxxxxxxxxxxxxxxxx
---
```

Lancez-la avec :

```bash
uv run python main.py maps/mon-aventure.txt
```

**Légende des caractères :**
| Caractère | Élément                   |
|-----------|---------------------------|
| (espace)  | Herbe (marchable)         |
| `x`       | Buisson (infranchissable) |
| `*`       | Cristal                   |
| `s`       | Spinner horizontal        |
| `S`       | Spinner vertical          |
| `b`       | Chauve-souris             |
| `O`       | Trou                      |
| `^`/`v`/`<`/`>` | Interrupteur      |
| `\|`/`—`  | Portail                   |
| `P`       | Point de départ du joueur |

---

## 🗂️ Structure du projet

```
main.py              — point d'entrée du jeu
gameview.py          — vue principale, boucle de jeu, rendu
player.py            — le joueur et ses mouvements
enemy.py             — classe abstraite pour les ennemis
spinner.py           — ennemi qui rebondit
bat.py               — ennemi qui vole en cercle
slime.py             — ennemi qui vous suit (pathfinding)
weapons.py           — système d'armes (classe abstraite)
sword.py             — l'épée
boomerang.py         — le boomerang
crystal.py           — les cristaux collectibles
crystal_effects.py   — effets des cristaux (slow, ghost, etc.)
hole.py              — les trous (danger zones)
switch_gate_system.py— interrupteurs et portails
map.py               — chargement et représentation de la carte
chunk.py             — système de chunks pour la map infinie
chunked_map.py       — gestionnaire de chunks
cell_types.py        — énumération des types de cellules
textures.py          — chargement des textures et animations
constants.py         — constantes du jeu
direction.py         — énumération des directions
vector.py            — classes Vec2 / Vec2i
mixins.py            — mixins réutilisables (DrawableSprite, Cleanup)
boundary.py          — zones de contrainte pour les ennemis
graph_utils.py       — utilitaires pour les graphes (navmesh)
profiler_helper.py   — helper de profilage (décorateur)
utils.py             — utilitaires divers
assets/              — images, sons
maps/                — fichiers de cartes (.txt)
tests/               — tests unitaires
```

---

## 🛠️ Développement

### Exécuter les tests

```bash
uv run pytest
```

### Vérifier le typage

```bash
bash typecheck.sh
```

Ce projet utilise `pyright` (types statiques) et `ruff` pour le linting.

---

## 🙏 Crédits

- **Bibliothèque graphique** : [arcade](https://api.arcade.academy/)
- **Assets** : [Top-Down Adventure Pack v1.0](https://pimen.itch.io/top-down-adventure-pack) par Pimen
- **Projet EPFL** — cours *Software Development*, printemps 2026
