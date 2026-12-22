# Balise

Outil de veille auto-hébergé destiné à une instance privée. Le service rassemble une interface française sans CDN, un planificateur, une base SQLite et une file persistante de notifications. Le déploiement principal passe par [la fiche Runtipi](../../apps/balise/metadata/description.md).

## Fonctionnement

1. Dans **Modules**, configurez les accès nécessaires. Un module « sans clé » peut rester inaccessible si le fournisseur limite les requêtes. Les accès doivent vous appartenir et les données être publiques ou autorisées.
2. Créez une veille dans **Vue d’ensemble**. Indiquez une URL complète pour Web et Vinted ou un identifiant pour les autres sources. Regroupez plusieurs veilles en leur donnant le même groupe.
3. Le premier relevé valide établit la référence. La page affiche les erreurs par veille et la date de la dernière réussite. Une erreur n’efface aucune version. Une réponse valide mais partielle peut néanmoins produire un changement.
4. Configurez les notifications, puis activez les canaux sur la veille. Une fois la référence disponible, **Modifier** permet de filtrer les champs qui déclenchent un envoi. Un filtre vide inclut tous les changements. L’historique conserve aussi ceux qui ne déclenchent pas d’envoi.
5. Les valeurs sont comparées par champ de premier niveau. Les listes sont comparées dans leur ensemble. Si un élément quitte un flux limité, cette disparition ne prouve pas sa suppression à la source. Une modification annulée entre deux passages peut échapper au suivi.
6. L’export ZIP fournit `veilles.json`, `historique.json` et les images disponibles dans `images/`. Les horodatages sont en secondes Unix. Un historique exporté peut contenir des informations personnelles et les URL complètes. Ne mettez aucun secret dans une URL de veille.

## Périmètre des 23 modules

| Module | Cible | Champs suivis et accès |
| --- | --- | --- |
| Page web | URL publique HTTP ou HTTPS | Texte initial limité à 60 000 caractères ou jusqu’à 5 sélecteurs CSS, 50 correspondances chacun. Pas de rendu JavaScript. |
| GitHub | Login | Profil et 15 derniers événements publics, jeton facultatif. |
| Reddit | Nom sans préfixe | Karma et 15 dernières publications. Jeton OAuth autorisé en lecture. |
| X / Twitter | @identifiant | Profil, compteurs, 10 messages récents si publics. Jeton Bearer avec droits de lecture du profil et des messages. |
| TikTok | me | Profil et compteurs de l’utilisateur autorisé. Accès Display API avec user.info.basic, user.info.profile et user.info.stats. |
| Discord | ID numérique | Profil et badges accessibles au bot. Fournir un jeton de bot, jamais un jeton de session utilisateur. |
| Snapchat | Identifiant | Titre, description et image Open Graph si publiés. |
| Vinted | URL /member/… | Métadonnées Open Graph et liens d’annonces du HTML initial. Inventaire potentiellement partiel. |
| YouTube | ID UC… | Flux Atom des vidéos récentes et titre de la chaîne. |
| Twitch | Login | Profil et direct Helix. Client ID et jeton. |
| Deezer | ID numérique | Profil et 50 premières playlists publiques. |
| Letterboxd | Identifiant | Journal RSS, films et notes disponibles. |
| AniList | Identifiant | Profil et statistiques animés/mangas via GraphQL. |
| MyAnimeList | Identifiant | Profil et statistiques via Jikan. |
| Strava | me | Profil et totaux de l’athlète autorisé par le jeton. |
| Duolingo | Identifiant | Série, XP et cours si l’interface JSON publique répond. |
| Steam | SteamID64 ou pseudo personnalisé | Profil, avatar et texte via XML communautaire. |
| Chess.com | Pseudo | Profil et derniers classements par cadence. |
| Genshin Impact | UID | Profil et vitrine de personnages via Enka.Network. |
| Honkai Star Rail | UID | Profil, progression et personnages exposés via Enka.Network. |
| Brawl Stars | Tag | Trophées, victoires et combattants. Clé Supercell autorisée pour l’IP sortante. |
| Clash Royale | Tag | Trophées, cartes, clan et victoires. Clé Supercell autorisée pour l’IP sortante. |
| osu! | ID ou pseudo | Profil et statistiques du mode principal. Jeton OAuth API v2. |

Un jeu d’identifiants est partagé par toutes les veilles d’un module. Le premier jeton doit être obtenu auprès du fournisseur. En cas de refus HTTP 401, Balise peut renouveler l’accès une fois pour Strava et TikTok avec les identifiants client et le jeton de renouvellement, et pour Twitch ou osu! avec les identifiants d’application. Tous les champs facultatifs de ce mécanisme doivent être remplis. Les autres jetons expirés sont à renouveler manuellement. Un fournisseur peut facturer les requêtes ou imposer son propre quota.

## Données, sécurité et limites

- Une instance, un administrateur. Les identifiants proviennent du formulaire Runtipi. Les sessions durent 12 heures au maximum et sont invalidées au redémarrage. Après dix échecs en cinq minutes, le formulaire bloque les nouvelles tentatives jusqu’à expiration de la fenêtre.
- Les paramètres des modules et des notifications sont chiffrés par Fernet avec une clé dérivée du secret aléatoire de Runtipi. Les relevés, les URL surveillées et les médias restent lisibles sur disque. Protégez les sauvegardes. Supprimer une veille efface ses versions et ses images non partagées de la base active.
- Pas de suivi d’adresses locales. Les requêtes HTTP de collecte contrôlent l’adresse de connexion, limitent les redirections et refusent les réponses de plus de 3 Mo. Les avatars JPEG, PNG, GIF et WebP sur HTTPS sont limités à 1 Mo chacun. Aucun contournement de connexion ou de CAPTCHA.
- Les versions périmées sont purgées toutes les heures, sauf le dernier relevé de chaque veille. La base réutilise les pages libérées. Surveillez l’espace disponible selon le volume de données et la fréquence. Jusqu’à 500 veilles et quatre collectes simultanées. Les échecs successifs espacent les tentatives.
- Les destinations HTTPS sont globales, avec activation par veille. Un webhook reçoit `id`, `timestamp`, `name`, `target`, `module` et `changedFields` avec `old` et `new`. Les envois sont retentés après 1, 5 puis 30 minutes. Dédupliquez les messages par identifiant de version. Les tests de canaux utilisent l’identifiant 0.
- Le serveur SMTP doit être public avec TLS sur 465 ou STARTTLS sur 587. Le bouton Tester expédie un message au destinataire enregistré. Les données envoyées à une intégration sortent du serveur.
- Sur Runtipi, le port TCP fixe 8296 est publié sans Traefik. Restreignez l’accès au LAN de confiance. Pour un proxy HTTPS, transmettez X-Forwarded-Proto avec la valeur https. Si HTTPS est obligatoire, la variable BALISE_SECURE=1 force les cookies sécurisés.

## Exécution locale facultative

Le fichier Compose autonome écoute sur la boucle locale et construit l’image depuis ce dossier. Définissez un mot de passe de 12 caractères minimum et conservez le secret généré, y compris au redémarrage.

```bash
umask 077
test -e .env || printf 'BALISE_SECRET=%s\n' "$(openssl rand -hex 32)" > .env
read -r -s -p "Mot de passe Balise " BALISE_PASSWORD
export BALISE_PASSWORD
docker compose up -d --build
unset BALISE_PASSWORD
```

Ouvrez http://127.0.0.1:8296 avec l’identifiant admin. La base est dans `./data/db`. Lors d’une recréation, fournissez à nouveau le mot de passe dans l’environnement. Sauvegardez le fichier .env hors du dépôt.

## Tests et publication

Depuis ce dossier, sous Linux glibc AMD64 ou ARM64 et Python 3.12, créez un environnement virtuel et lancez les tests hors ligne après installation des dépendances.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: --require-hashes -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
```

La suite repose sur des réponses simulées des 23 sources. Elle ne confirme pas la disponibilité en direct, les quotas, les autorisations d’une application tierce ni la délivrabilité SMTP. Une validation sur le serveur avec les clés du propriétaire reste nécessaire.

La fiche utilise l’image officielle Python et une révision Git immuable. Le premier démarrage requiert Docker Hub, raw.githubusercontent.com et PyPI. Après téléchargement, le programme vérifie les empreintes des neuf fichiers, puis celles des dépendances. Il s’exécute sous l’UID 10001. Les dépendances sont mises en cache par révision et architecture sous `/data/runtime`. La base est dans `/data/db`. Seul ce dernier dossier et la configuration Runtipi sont nécessaires pour une restauration.

Pour une nouvelle version, validez les fichiers sources dans Git, exécutez `python3 package_runtipi.py "$(git rev-parse HEAD)"` à partir de cette révision, puis incrémentez la version, la révision du catalogue et la date de mise à jour dans la fiche. Vérifiez que le commit référencé restera accessible sur GitHub. Les mises à jour ne modifient pas automatiquement le code d’un déploiement existant.
