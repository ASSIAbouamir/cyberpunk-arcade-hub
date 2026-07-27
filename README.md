# Retro Arcade Hub (Snake, Pong & Breakout)

Un hub de jeux rétro développé en Python avec la bibliothèque **Pygame**. 
Ce projet intègre trois jeux classiques revisités avec une esthétique cyberpunk néon moderne, des effets de vibration d'écran, des traînées de balles, des cascades de particules et un système de redimensionnement dynamique.

---

## 🎮 Jeux inclus

1. **Snake Stylé** : Guidez le serpent, mangez les pommes lumineuses, et survivez aux accélérations. Comporte des effets de particules et des affichages de score flottants.
2. **Pong Néon** : Affrontez une IA réactive dans un face-à-face néon ultra-fluide à 60 FPS avec traînée de balle et vibrations lors des chocs. (Premier à 5 points).
3. **Breakout Cyber (Casse-briques)** : Détruisez des grilles de briques colorées avec physique de rebond angulaire et explosions de blocs en particules.

---

## ⚙️ Prérequis

- Python 3.6 ou supérieur (Prend en charge Python 3.14)
- **Pygame** ou **Pygame-CE** (Community Edition)

---

## 🚀 Installation & Lancement

1. Accédez au dossier du projet :
   ```bash
   cd snake-game-main
   ```

2. Installez la bibliothèque requise :
   - Pour Python 3.14+ (Recommandé) :
     ```bash
     pip install pygame-ce
     ```
   - Pour les versions antérieures de Python :
     ```bash
     pip install pygame
     ```

3. Lancez le Hub d'arcade :
   ```bash
   python main.py
   ```

---

## 🕹️ Commandes de Jeu

### Menu Principal
- **Souris** : Survolez les cartes de jeu pour activer l'effet de lueur et cliquez pour lancer un jeu.
- **ESC / Q** : Quitter le Hub.

### Snake Stylé
- **Flèches directionnelles** ou **WASD/ZQSD** : Déplacer le serpent.
- **P** : Mettre en pause.
- **ESC** : Retourner au menu principal.
- **C** (Écran de fin) : Rejouer.

### Pong Néon
- **Souris** (Déplacement vertical) ou **Flèches UP/DOWN / Touches W-S/Z-S** : Déplacer votre raquette.
- **P** : Mettre en pause.
- **ESC** : Retourner au menu principal.
- **C** (Écran de fin) : Rejouer.

### Breakout Cyber (Casse-briques)
- **Souris** (Déplacement horizontal) ou **Flèches LEFT/RIGHT / Touches A-D** : Déplacer la raquette.
- **Clic Gauche** ou **ESPACE** : Lancer la balle (au début de la manche).
- **P** : Mettre en pause.
- **ESC** : Retourner au menu principal.
- **C** (Écran de fin) : Rejouer.

---

## 🎨 Caractéristiques visuelles
- **Thème néon** cohérent pour une immersion rétro.
- **Glow Borders** interactifs sur le menu principal.
- **Système de particules** et traînées cinétiques fluides.
- **Screen Shake (Secousses d'écran)** sur les impacts forts de balle.
- **Redimensionnement dynamique** de la fenêtre qui recalcule et adapte la zone de jeu en temps réel.
