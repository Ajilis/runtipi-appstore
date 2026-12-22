# Balise 0.1.0

Balise vérifie des pages web et des profils à intervalles réguliers. Elle conserve les versions, compare les champs et envoie les alertes que vous choisissez. L’interface est en français. Un seul compte administrateur gère les veilles.

## Installation sur Runtipi

1. Vérifiez que le port TCP **8296** est disponible. La publication est fixe, sans Traefik. Gardez cette valeur dans le formulaire.
2. Choisissez un identifiant et un mot de passe unique de 12 caractères ou plus. La conservation par défaut est de 90 jours. Runtipi génère la clé de chiffrement des paramètres.
3. Cliquez sur **Installer**. Le premier lancement utilise Docker Hub, GitHub Raw et PyPI pour obtenir l’image Python, les sources et les dépendances. Les empreintes des fichiers et des dépendances sont contrôlées avant le démarrage. Le cache est réutilisé après redémarrage.
4. Depuis le réseau de confiance, ouvrez **http://IP_DU_SERVEUR:8296**. L’adresse de contrôle est `/api/health`. La réponse attendue est `{"ok": true}`.
5. Ouvrez **Nouvelle veille**, choisissez une page publique dont vous êtes responsable, indiquez éventuellement un sélecteur CSS comme `.prix`, puis créez la veille. Le premier relevé établit la référence. Après une modification de la page, lancez une nouvelle vérification et ouvrez **Historique** pour voir les deux valeurs.

Le port Docker écoute sur les interfaces de l’hôte. Limitez-le au réseau de confiance avec les règles réseau de l’hôte. N’ouvrez pas le port sur Internet. Utilisez HTTPS via un proxy ou un tunnel de confiance pour tout accès distant. Même sur le réseau local, HTTP ne chiffre pas les identifiants en transit.

## Sources et alertes

- **14 modules sans clé obligatoire** couvrent Page web, GitHub, YouTube, Steam, Chess.com, Genshin Impact, Honkai Star Rail, Deezer, Letterboxd, AniList, MyAnimeList, Duolingo, Vinted et Snapchat.
- **9 modules avec accès à configurer** couvrent Reddit, X, TikTok, Discord, Twitch, Strava, osu!, Brawl Stars et Clash Royale. Saisissez les jetons dans **Modules**, jamais dans Git. TikTok et Strava lisent le compte autorisé par le jeton avec la cible `me`.
- **Notifications** permet de configurer un webhook JSON HTTPS, Discord ou un serveur SMTP public chiffré. Après avoir testé le canal, activez-le dans chaque veille concernée. Le test envoie un vrai message de démonstration.
- **Historique** permet de filtrer par veille et de télécharger un ZIP avec les versions JSON et les avatars archivés. L’archivage des images est facultatif.

La fréquence va de six minutes à un jour. Les vérifications utilisent les contenus accessibles sans interaction ou les autorisations fournies. Le module Web traite le HTML reçu, sans exécuter JavaScript. Les pages internes du LAN ne sont pas acceptées. Vinted et Snapchat peuvent ne fournir que leurs métadonnées publiques. Les quotas, le pays et les restrictions de chaque fournisseur peuvent limiter ou empêcher la collecte. Une erreur de collecte conserve la version précédente.

## Sauvegarde et dépannage

Arrêtez Balise avant de copier `${APP_DATA_DIR}/data/db` ainsi que la configuration Runtipi contenant `BALISE_SECRET`. Conservez la clé séparément en lieu sûr. Sans elle, les paramètres chiffrés deviennent illisibles. Les relevés et médias sont stockés en clair dans SQLite. Le cache `data/runtime` peut être reconstruit avec Internet. L’export ZIP ne remplace pas une sauvegarde de la base.

Si Balise ne démarre pas, consultez les journaux du conteneur. Vérifiez les accès HTTPS sortants, la disponibilité du port, le mot de passe, la clé d’origine et les droits en écriture du volume pour l’UID 10001. Lors d’une mise à jour, sauvegardez d’abord, puis conservez le volume et la clé. Pour revenir en arrière, restaurez ensemble la version précédente et sa sauvegarde.

[Documentation technique et limites par source](https://github.com/Ajilis/runtipi-appstore/tree/main/sources/balise)
