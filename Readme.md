# CTFd Discord Watcher Bot

## 🎓 Cadre de Réalisation
* **Contexte académique** : Ce projet a été réalisé dans le cadre de mon cursus en **BUT Informatique** (IUT).
* **Méthodologie** : Le développement a suivi une approche **Agile Scrum**, incluant des cycles de développement itératifs et des échanges constants avec un client pour répondre à des besoins précis d'engagement communautaire.
* **Objectif** : Créer un pont entre l'infrastructure technique (CTFd sur VPS) et le canal de communication principal des participants (Discord).

## 📝 Description
`CTFd Discord Watcher` est un bot d'automatisation développé en Python qui surveille en temps réel l'activité d'une instance CTFd via son API REST. Il assure une diffusion instantanée des informations critiques pour maintenir une dynamique de compétition élevée.

## ✨ Fonctionnalités
* **Monitoring des Annonces** : Interroge l'API des notifications toutes les 15 secondes et relaie les nouvelles annonces officielles via des embeds Discord détaillés.
* **Suivi Intelligent des Challenges** : Annonce l'ouverture de nouveaux défis dès qu'ils deviennent visibles. Le bot intègre une vérification automatique des prérequis : un défi n'est annoncé que si ses "challenges parents" ont été résolus par au moins un joueur.
* **Architecture Asynchrone** : Utilise `discord.py` et `asyncio` pour effectuer un polling non-bloquant, garantissant une réactivité optimale sans interrompre les autres processus du bot.

## 🛠️ Configuration et Installation

### Prérequis
* Python 3.8+
* Un jeton d'accès API (Token) généré sur votre instance CTFd.
* Un token de bot Discord via le portail développeur Discord.

### Installation
1. Clonez ce dépôt sur votre serveur ou VPS.
2. Installez les dépendances nécessaires : `pip install discord.py requests`.
3. Configurez les variables suivantes dans le fichier `Bot.py` :
    * `CTFD_URL` : L'adresse de votre instance.
    * `CTFD_API_TOKEN` : Votre token d'administrateur CTFd.
    * `DISCORD_BOT_TOKEN` : Le token de votre bot Discord.
    * `DISCORD_CHANNEL_ID_NOTIFS` & `CHALLENGES` : Les IDs des salons cibles.

4. Lancez le bot : `python Bot.py`.

## ⚙️ Détails Techniques
Le bot utilise une session persistante via `requests.Session()` pour optimiser les performances des requêtes API. Il stocke localement les IDs des notifications et défis déjà vus pour éviter les doublons lors du polling.