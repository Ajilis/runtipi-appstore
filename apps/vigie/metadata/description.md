# Vigie Patrimoine

**Version du catalogue Runtipi : 39** · **Version de Vigie : 1.8.3** · **Runtipi minimum : 4.9.1**

## 1. Pourquoi Vigie ?

Savoir à tout moment **ce que l'on possède et ce que l'on doit**, tous établissements confondus, sans y passer ses soirées.

Un patrimoine est éparpillé : comptes courants et livrets dans plusieurs banques, assurance-vie, PEA, épargne salariale, crypto-actifs, or, résidence principale, crédits en cours, argent prêté à un proche. Pour en avoir une vue d'ensemble, on finit souvent avec un tableur qu'on oublie de tenir à jour, ou avec un agrégateur en ligne qui exige les identifiants de ses banques et conserve ses données chez un tiers.

Vigie prend le parti inverse :

- **Pas de mouvements à saisir.** On ne gère ni opérations ni budget : pour chaque avoir, on note simplement sa valeur à une date (relevé, estimation). Vigie conserve chaque valeur et en tire l'historique, les tendances et les répartitions. Une mise à jour mensuelle prend quelques minutes.
- **Privé et auto-hébergé.** Les données restent sur votre serveur, dans votre installation Runtipi. Aucun identifiant bancaire n'est demandé et aucun montant ne quitte votre serveur. Les seuls échanges avec l'extérieur (nom d'un établissement recherché, logos, taux de la BCE, adresse d'un bien quand vous demandez son estimation, adresse publique d'un portefeuille crypto et cours des crypto-actifs) sont décrits plus bas. L'application s'ouvre sur le réseau local ou à distance par Cloudflare Tunnel, avec double authentification.
- **Une vue globale et utile.** Patrimoine net (passifs déduits), évolution dans le temps, répartition par catégorie, établissement, titulaire, devise et liquidité, écart à l'allocation visée : de quoi décider d'un rééquilibrage, d'une épargne de précaution ou d'un remboursement anticipé.
- **Pensé pour un foyer.** Plusieurs comptes, et **chacun a son propre patrimoine** (avoirs, catégories, objectifs, réglages, journal) ; invitations par e-mail ; partage de n'importe quel avoir détenu à plusieurs (compte joint, bien en indivision, crédit à deux), chacun ne comptant que sa part.

Vigie n'est ni un logiciel de comptabilité, ni un outil de conseil financier ou fiscal : les estimations et plus-values affichées sont indicatives.

## 2. Fonctionnalités

### Avoirs et catégories

- **Avoirs** : un compte, un placement, un bien ou un crédit, avec son nom, sa catégorie, son établissement, son titulaire, sa devise, sa liquidité et des notes. Une valeur par date ; enregistrer une valeur à une date existante la remplace.
- **13 catégories par défaut, propres à chaque compte** : comptes courants, épargne réglementée, assurance-vie, bourse, épargne retraite, épargne salariale, immobilier, crypto-actifs, métaux précieux, prêts accordés, autres actifs, crédits immobiliers et autres crédits. Elles se renomment, se réordonnent et s'ajoutent librement (actif ou passif, liquidité par défaut, allocation cible, pictogramme parmi 22).
- **Titulaires** : Moi, Conjoint, Commun ou tout autre nom, en liste déroulante ; ajout, renommage, fusion et suppression dans Réglages.
- **Liste des avoirs** groupée par catégorie, avec recherche, mini-courbe, dernière mise à jour et variation. Un avoir se clôture (il sort des totaux, son historique reste) puis se rouvre, ou se supprime.
- **Détail d'un avoir** : valeur actuelle, courbe, historique complet des valeurs avec écarts, et saisie d'une nouvelle valeur.
- **Mise à jour rapide** : un seul écran pour actualiser tous les avoirs à une date, bouton « Inchangée », filtre « à actualiser » et estimation du nouveau patrimoine net avant d'enregistrer.
- **Rappels** : un avoir dont la valeur date de plus de 45 jours (réglable par chaque compte) est signalé « à actualiser ».
- **Montants au format 12.500,50 €** : un point sépare les milliers, une virgule les décimales, partout dans l'application, le journal et les notes d'estimation. À la saisie, « 12.500 », « 12 500 » et « 12500 » donnent le même montant ; « 12,5 » ou « 12.50 » restent des décimales. Les exports CSV gardent des nombres sans séparateur de milliers pour les tableurs.

### Tableau de bord

- **Patrimoine net**, total des actifs et des passifs, en devise de référence.
- **Variations** sur 1 mois, sur 1 an et depuis janvier.
- **Courbe d'évolution** sur 3 mois, 6 mois, 1 an, 3 ans ou depuis le début, avec infobulle.
- **Répartitions** par catégorie (avec l'**allocation cible** et l'écart en euros), par établissement, par titulaire et par devise.
- **Liquidité des actifs** : disponible, sous quelques semaines, bloqué ou illiquide.
- **Avoirs à actualiser** et **mode discret** qui masque tous les montants d'un clic.
- **Bilan patrimonial à imprimer** (1.5.0) : bouton **Bilan à imprimer** du tableau de bord. Une synthèse datée, à la date du jour ou à une date passée (au 1er janvier, au 31 décembre…), qui met en avant le **patrimoine net**, les **disponibilités liquides** et les **plus-values latentes**, puis actifs et passifs, variations, évolution sur 12 mois, actifs par catégorie avec l'allocation cible, liquidité, passifs, plus-values latentes, répartition par établissement, titulaire et devise, et détail de chaque avoir (valeur connue à la date, quote-part). **Imprimer ou enregistrer en PDF** depuis la fenêtre d'impression, en A4 paysage, en couleur avec les logos des établissements et des crypto-actifs, toujours en clair même en thème sombre.

### Prêts et crédits

- **Échéancier automatique** pour un prêt accordé (catégorie « Prêts accordés ») ou un crédit souscrit : à partir du montant, du taux, de la durée et de la date de versement, Vigie calcule chaque mois le capital restant, en **mensualités constantes** (fixes au centime, comme un tableau bancaire) ou **in fine**.
- Aperçu immédiat de la mensualité, du capital restant et du coût des intérêts ; **tableau d'amortissement** complet, prochaine échéance, intérêts perçus ou payés.
- **Remboursement anticipé ou renégociation** en modifiant l'échéancier, sans perdre l'historique ; retour à la saisie manuelle possible à tout moment.

### Immobilier

- **Valeur d'achat et date d'achat** distinctes de la **valeur actuelle**, qui est historisée.
- **Quote-part de propriété** de 0,01 % à 100 % : on saisit la valeur du bien entier, le patrimoine compte sa part.
- **Estimation sur demande** à partir des ventes DVF, via le service tiers GeoRegistry : valeur, fourchette et nombre de ventes comparables, compte rendu ajouté aux notes. L'adresse, le type, la surface et l'état ne sont transmis qu'au clic sur « Estimer ».
- **Plus-value latente brute** (valeur actuelle moins prix d'achat, à hauteur de la quote-part).

### Plus-values latentes des autres placements

- Pour l'or, la crypto, la bourse et les autres actifs, un **prix de revient** et une **date d'acquisition** facultatifs donnent le **gain ou la perte latente brute**, dans le détail de l'avoir et en synthèse sur la page Avoirs, convertis en devise de référence. Ni frais, ni fiscalité, ni mouvements ne sont modélisés.

### Crypto-actifs

- **Actif choisi dans une liste déroulante** : Bitcoin, Ether, USDC et USDT (réseau Ethereum), Solana, Litecoin, Dogecoin et XRP se suivent **par adresse blockchain** ; BNB, Cardano, Polkadot, Avalanche, TRON, Chainlink, Stellar, Cosmos et Monero **par quantité saisie**.
- **Par adresse** : Vigie lit la quantité détenue à l'adresse publique du portefeuille sur un explorateur public (mempool.space, litecoinspace.org, PublicNode pour Ethereum, RPC public Solana, BlockCypher, XRPL Cluster), puis la **valorise au cours du jour** (CoinGecko) dans la devise de l'avoir. Le format de l'adresse est vérifié à la saisie.
- **Actualisation automatique** à l'enregistrement, peu après le démarrage puis **toutes les 6 heures**, et à la demande (**Actualiser maintenant**). Une valeur par jour dans l'historique, avec la quantité et le cours en note (« Auto : 0,6221 BTC × 61.234,56 EUR ») ; la courbe et les totaux se mettent à jour seuls.
- **Détail de l'avoir** : actif, adresse abrégée avec lien vers l'explorateur, quantité, cours retenu, date et heure de la dernière actualisation. En cas d'échec (explorateur ou CoinGecko indisponible), le message s'affiche et la dernière valeur calculée est conservée.
- **Valeur à la main** toujours possible : on indique l'actif sans suivi automatique, comme avant.
- **Prix de revient (PRU)** (1.8.0) : achats et ventes datés, prix de revient unitaire moyen pondéré, plus-values latente et réalisée, quantité déduite des opérations en suivi par quantité, écart signalé en suivi par adresse.
- **Logo de l'actif** (1.6.0) sur la ligne de l'avoir, dans son détail et dans le formulaire, l'établissement restant en médaillon. Logo demandé une fois à CoinGecko puis servi par Vigie ; le symbole (BTC, ETH…) s'affiche en attendant.
- **Limites** : une adresse par avoir. Un portefeuille à plusieurs adresses (portefeuille HD, Ledger, Trezor…) se suit avec un avoir par adresse ou en quantité saisie. Les jetons hors réseau Ethereum (USDC sur Solana, par exemple) et les montants placés sur une plateforme d'échange se suivent en quantité.
- **Confidentialité** : seuls l'adresse publique et le nom de l'actif sont envoyés, jamais un montant, un nom ou une clé ; ne saisissez jamais de clé privée ni de phrase de récupération. Une adresse publique dévoile son solde à qui la connaît : l'explorateur interrogé voit l'adresse IP de votre serveur. L'administrateur coupe ces échanges dans **Réglages → Sécurité** (« Lire les soldes et les cours des crypto-actifs ») ou par `CRYPTO_LOOKUPS=false`.

### Établissements et logos

- **Suggestions dès la 3e lettre** dans le champ Établissement, sans tenir compte des accents ni des majuscules, y compris par ancien nom (« Boursorama » propose BoursoBank) ; saisie libre toujours possible.
- **Annuaire enrichi en direct** au-delà du catalogue embarqué de 73 établissements : OpenFinTech (liste quotidienne vérifiée par empreinte SHA-256), Wikidata et le registre public des entreprises (activités financières). Seul le texte recherché est envoyé à ces services, et les résultats restent disponibles si une source tombe.
- **Pastille d'établissement** dans les listes, les répartitions et la mise à jour rapide : icône carrée venant d'OpenFinTech, de Wikidata ou du site officiel (avec le service d'icônes de Google en dernier recours), sinon un monogramme coloré.
- **Logo complet** (souvent horizontal) affiché dans le détail d'un avoir.
- **Réglages → Établissements** : état du logo de chaque établissement, recherche à la demande, et **image personnelle** (PNG, JPEG, WebP ou SVG) pour n'importe quel établissement, même hors catalogue.
- Chaque source extérieure se désactive dans le fichier de configuration.

### Devises

- **Devise de référence** au choix parmi 30 devises ; avoirs dans n'importe laquelle d'entre elles.
- **Taux de change** communs à tous les comptes : récupérés auprès de la **Banque centrale européenne** par chacun, ou saisis à la main par l'administrateur ; un avoir sans taux est signalé. La devise de référence est commune au serveur.

### Comptes, foyer et partage

- **Un patrimoine par compte** : avoirs, catégories et allocation cible, titulaires, délai de rappel, tableau de bord, historique, journal, exports et restauration sont personnels. Les autres comptes, administrateur compris, ne voient ni vos avoirs ni vos montants, sauf ce que vous partagez.
- **Rôles** : **Utilisateur** (rôle par défaut : gère son propre patrimoine), **Administrateur** (son patrimoine, plus les comptes, les e-mails, la sécurité, les taux saisis à la main, les sauvegardes et les logos) et **Lecture seule** (ne crée rien, consulte les avoirs que d'autres comptes lui partagent). Supprimer un compte qui a des avoirs les supprime avec lui, après une seconde confirmation.
- **Invitations par e-mail** : la personne reçoit un lien valable 7 jours et à usage unique, choisit son identifiant et son mot de passe, puis arrive connectée. Sans e-mail, un lien peut être transmis à la main ; l'ajout direct avec un mot de passe provisoire reste possible.
- **Partage d'un avoir** avec un autre compte du serveur (compte joint, livret, assurance-vie, bien immobilier, crédit…) : bouton **Partager cet avoir** dans le détail de l'avoir, quote-part proposée (la moitié par défaut, ou la part non attribuée d'un bien en indivision). Le destinataire voit la demande **en haut de ses Avoirs et de son tableau de bord**, avec **Accepter** et **Refuser** (et un e-mail si l'envoi est configuré, que le titulaire peut **renvoyer** tant que la demande attend). Chaque avoir indique s'il est **partagé ou non**, avec qui, **depuis quand** et si le destinataire **a approuvé**, est **en attente** ou **a refusé** ; une étiquette le résume dans la liste. Après accord, chacun ne compte que sa part ; le destinataire voit l'avoir en lecture seule. Le partage se retire à tout moment.
- **Répartition visible et corrigeable** (1.4.0) : la demande de partage montre la répartition complète (vous, chaque personne, la part **hors Vigie** d'une personne sans compte ici) avant l'envoi. **Corriger la répartition**, dans le détail de l'avoir, modifie votre part et celle de chaque personne : votre part et les demandes non encore acceptées changent tout de suite ; une part **déjà acceptée ne change qu'avec l'accord de la personne** (proposition en haut de ses Avoirs avec Accepter et Refuser, et e-mail si l'envoi est configuré), la répartition actuelle restant en place d'ici là. La correction vaut pour tout l'historique et s'inscrit au journal de chacun. Filtre **Seulement les avoirs partagés** dans les Avoirs, avec la répartition sur chaque ligne.
- **Quote-part** : pour un compte joint ou un placement à deux, indiquez votre part (100 % par défaut) ; seule celle-ci entre dans votre patrimoine.
- **Mon compte** : prénom, nom, adresse e-mail, mot de passe, double authentification, sessions ouvertes (les connexions mémorisées y sont signalées), mon journal.
- **Rester connecté** : case sur l'écran de connexion, cochée par défaut dans l'application installée. La connexion est mémorisée sur l'appareil jusqu'à 30 jours sans utilisation (réglable, ou retirée, dans Réglages → Sécurité) et se prolonge à chaque usage ; sans la case, elle se ferme avec le navigateur ou après le délai d'inactivité.

### Sécurité et contrôle d'accès

- Comptes personnels, mots de passe de 10 caractères minimum hachés avec **scrypt** ; **double authentification TOTP** (Aegis, 2FAS, Google Authenticator, Bitwarden…) avec 10 codes de secours, facultative ou obligatoire pour tous (case du formulaire Runtipi ou Réglages → Sécurité).
- **Blocage** temporaire du compte après 5 échecs, **limitation par adresse IP**, déconnexion après 2 h d'inactivité et durée maximale de session (valeurs par défaut, réglables), **sessions visibles et révocables**.
- **« Mot de passe oublié »** : lien valable 1 heure, réponse identique que le compte existe ou non, demandes limitées, sessions fermées et e-mail d'avis après le changement.
- **Journal** : chacun consulte le sien dans **Mon compte** ; celui de l'administrateur montre les connexions, la sécurité et l'administration de tous les comptes, sans le détail du patrimoine des autres.
- Le **premier compte ne peut être créé que depuis le réseau local**, jamais à travers Cloudflare Tunnel.
- Protection CSRF, en-têtes de sécurité stricts (CSP, anti-iframe), cookies `HttpOnly` et `SameSite=Strict`, `Secure` en HTTPS ; secrets TOTP et mot de passe SMTP chiffrés (AES-256-GCM).
- **Réglages → Sécurité** : durées de session, seuils de blocage, double authentification et logos modifiables par un administrateur, après confirmation de son mot de passe.

### E-mails

- **Serveur SMTP** au choix (STARTTLS, SSL/TLS ou relais local), préréglages Gmail, iCloud, OVHcloud, Free, Orange, SFR et Brevo, et **e-mail de test** avant d'enregistrer, avec des erreurs expliquées en clair.
- Messages envoyés : invitations, liens « Mot de passe oublié », avis de changement de mot de passe, propositions de partage. Les liens utilisent toujours l'adresse publique enregistrée.

### Données, exports et sauvegardes

- **Exports** de votre patrimoine : JSON complet (avoirs, historique, échéanciers, réglages), avoirs et historique en CSV (point-virgule et virgule décimale, ouverture directe dans Excel ou LibreOffice).
- **Restauration** de son propre export JSON par chaque compte, précédée d'une sauvegarde automatique : seuls ses avoirs, ses catégories et ses réglages sont remplacés, jamais ceux des autres comptes.
- **Sauvegardes quotidiennes** de la base (heure et durée de conservation réglables), téléchargeables depuis Réglages, incluses dans les sauvegardes Runtipi.
- Évolutions de la base par **migrations additives** appliquées au démarrage : aucune donnée n'est supprimée lors d'une mise à jour.

### Interface et application installable

- Interface en français, **responsive de 320 px à l'écran large** (menu repliable, tableaux en cartes sur téléphone, cibles tactiles de 44 px), **thème clair ou sombre** selon l'appareil, pictogrammes par catégorie.
- **Réglages en onglets** : Général, Titulaires, Devises, Établissements, Données, E-mails et Sécurité.
- **Application installable (PWA)** sur téléphone, tablette et ordinateur via l'adresse HTTPS : icône, raccourcis, fenêtre autonome. Seule l'interface est mise en cache, jamais les données ; écran hors ligne et reconnexion automatique.

### Installation et exploitation

- **Application Runtipi** (4.9.1 minimum), un seul conteneur, image `ghcr.io/ajilis/vigie` pour amd64 et arm64.
- **Accès réseau** : port 8289 publié directement, sans Traefik ; ouverture par `http://IP_DU_SERVEUR:8289` sur le réseau local et par **Cloudflare Tunnel** depuis l'extérieur. Détails dans « Installation » plus bas.
- **Données persistantes** dans `APP_DATA_DIR/data/` : fichier de configuration `config/vigie.env`, base `db/vigie.sqlite` et `backups/`.

## Nouveautés par version

### Version 1.8.3 : partage visible avec un bloqueur de publicité

- Avec un bloqueur de publicité (uBlock Origin, AdGuard…) utilisant une liste « réseaux sociaux » (AdGuard Social Media, Fanboy Social), le bandeau de partage, la section Partage et les boutons « Partager ce bien » et « Corriger la répartition » disparaissaient du détail des avoirs. Ces listes masquent sur tous les sites les blocs nommés comme des boutons de partage vers les réseaux sociaux (`.share-panel`, `.share-top`…), et Vigie utilisait ces mêmes noms. Les blocs de partage de Vigie portent désormais d'autres noms, et un test vérifie qu'aucun nom de l'interface ne ressemble à ceux que visent ces listes.

### Version 1.8.2 : plus d'ancienne interface servie par un cache (Cloudflare)

- Le code de l'interface est désormais chargé depuis une adresse propre à chaque version (`/v/1.8.2/app.js`) au lieu d'un paramètre (`app.js?v=1.8.2`). Un cache placé devant Vigie qui ignore les paramètres d'adresse, comme Cloudflare réglé sur « Ignore Query String », pouvait continuer à servir un ancien `app.js` après une mise à jour : dans un navigateur, le détail des avoirs n'affichait alors ni le partage ni la répartition, alors que la version indiquée était à jour.
- Une page restée ouverte pendant une mise à jour reçoit le code actuel sans qu'il soit gardé en cache sous l'ancien numéro, puis se recharge d'elle-même.

### Version 1.8.1 : répartition juste pendant une demande de partage

- Pendant qu'une demande de partage attend l'accord, la répartition du détail affichait votre part actuelle en plus de la part demandée (par exemple 100 % + 50 % = 150 %) avec le message « Le total dépasse 100 % ». Elle montre désormais votre part après l'accord, avec votre part actuelle entre parenthèses (« Vous (100 % jusqu'à l'accord) 50 % »), et le total reste à 100 %. Même correction sur la ligne de l'avoir dans la liste (« Vous 50 % (après accord) »).

### Version 1.8.0 : prix de revient (PRU) des crypto-actifs

- Dans le détail d'un avoir crypto, nouvelle section **Prix de revient (PRU)** : on ajoute ses **achats et ventes datés** (quantité, montant payé ou reçu, frais, note), on peut les modifier ou les supprimer.
- Vigie calcule le **prix de revient unitaire moyen pondéré** (PRU), le prix de revient de la quantité restante, la **plus-value latente** (valeur actuelle − prix de revient, avec le pourcentage), la **plus-value réalisée** à chaque vente et le total investi. Méthode du coût moyen pondéré : une vente retire une part du coût proportionnelle à la quantité vendue, sans changer le PRU de ce qui reste.
- En suivi **par quantité**, la quantité suivie devient celle des opérations ; en suivi **par adresse**, la quantité reste celle lue sur la blockchain et un écart éventuel est signalé (frais de réseau, transfert, opération oubliée).
- Garde-fous : pas de vente au-delà de la quantité détenue à sa date ; l'actif ne change plus tant que des opérations existent.
- La plus-value latente des listes, du détail et du bilan utilise ce prix de revient. Les opérations sont incluses dans l'export JSON, restaurées avec lui et inscrites au journal.
- Le calcul sert au suivi du patrimoine ; pour l'impôt, la méthode française porte sur l'ensemble du portefeuille crypto.

### Version 1.7.0 : bilan en paysage, en couleur et avec les logos

- Le bilan s'imprime et s'enregistre en PDF au **format paysage** (A4) : page 1 avec le bandeau, les chiffres clés, la courbe sur 12 mois et la répartition des actifs ; page 2 avec la liquidité, les passifs, les plus-values latentes et les répartitions par établissement, titulaire et devise ; puis le détail des avoirs.
- **Couleurs** : bandeau aux couleurs de Vigie, cartes colorées pour le patrimoine net, les disponibilités liquides, les plus-values latentes et la variation du patrimoine ; barre de répartition et pastilles par catégorie (palette lisible par les daltoniens, toujours accompagnée du nom et du montant) ; liseré de couleur pour chaque catégorie du détail.
- **Logos** : logo de Vigie dans le bandeau, logos des établissements et des crypto-actifs dans les répartitions, les plus-values et le détail des avoirs, pictogrammes des catégories. L'impression attend le chargement des logos pour qu'ils figurent dans le PDF.
- Détail des avoirs en colonnes (établissement, titulaire, date de la valeur, quote-part, votre part) ; sur téléphone, ces informations passent sous le nom de l'avoir.

### Version 1.6.0 : logo des crypto-actifs

- Chaque avoir crypto dont l'actif est choisi affiche le **logo du crypto-actif** (pastille ronde) : dans la liste des avoirs, la mise à jour rapide, l'en-tête du détail et le panneau Crypto-actif, ainsi qu'en aperçu dans le formulaire dès que l'actif est choisi. L'établissement (Ledger, Binance…) reste visible en médaillon.
- Les logos sont demandés une fois à CoinGecko (seuls les noms des actifs sont transmis), enregistrés dans la base puis servis par Vigie : le navigateur ne contacte aucun service extérieur. Nouvel essai après 30 jours. Aucun logo n'est livré avec l'application : ils appartiennent à leurs projets respectifs. En attendant, ou si les services externes des crypto-actifs sont coupés, le symbole (BTC, ETH…) s'affiche.

### Version 1.5.1 : le bilan met en avant l'essentiel

- En tête du bilan, trois chiffres clés : **patrimoine net** (avec le total des actifs et des passifs), **disponibilités liquides** (part des actifs, et ce qui est mobilisable sous quelques semaines) et **plus-values latentes** (gain brut, pourcentage sur le prix de revient, nombre d'avoirs concernés).
- Nouveau tableau **Plus-values latentes par avoir** : prix de revient de votre part, valeur actuelle et plus-value, avec le total en devise de référence.

### Version 1.5.0 : bilan patrimonial à imprimer ou en PDF

- Bouton **Bilan à imprimer** sur le tableau de bord : une page de synthèse datée, avec l'en-tête (votre nom, date du bilan, date d'édition), le patrimoine net, les totaux d'actifs et de passifs, les variations sur 1 mois, 1 an et depuis le 1er janvier, et la courbe des 12 derniers mois.
- Tableaux : actifs par catégorie (montant, part, allocation cible), liquidité, passifs, plus-values latentes, actifs par établissement, titulaire et devise, et **détail de chaque avoir** (valeur et date de cette valeur, quote-part, montant en devise d'origine et en devise de référence).
- **Bilan à une date passée** (par exemple au 1er janvier) : chaque avoir y figure avec la dernière valeur connue à cette date ; un avoir clôturé ensuite y figure encore. Les conversions utilisent les taux de change actuels, ce que précise le pied de page.
- Options : sans la courbe, sans les répartitions ou sans le détail des avoirs. **Imprimer ou enregistrer en PDF** ouvre la fenêtre d'impression (« Enregistrer au format PDF ») ; mise en page A4, toujours claire même en thème sombre. Le mode discret masque aussi les montants du bilan.

### Version 1.4.0 : corriger la répartition d'un avoir partagé

- **Corriger la répartition** (détail de l'avoir, en tête et dans la section Partage) : votre part, la part de chaque personne et le reste **hors Vigie** (personne sans compte ici), avec une barre de répartition et un total qui ne peut pas dépasser 100 %.
- Votre propre part et les demandes pas encore acceptées changent **tout de suite**. Une part **déjà acceptée** ne change qu'**avec l'accord de la personne** : elle voit la proposition en haut de ses Avoirs et dans la fiche (« 50 % → 30 % », avec la valeur de sa part avant et après), reçoit un e-mail si l'envoi est configuré, et choisit **Accepter** ou **Refuser**. D'ici là, toute la répartition actuelle reste en place ; avec plusieurs personnes concernées, elle s'applique au dernier accord.
- Le titulaire suit la correction dans la fiche : en attente, refusée (par qui, quand) ou annulée (avec la raison : nouvelle demande de partage, partage retiré, quote-part modifiée…). Il peut l'annuler ou en envoyer une nouvelle, qui remplace la précédente.
- Une correction répare une erreur de saisie : elle vaut pour **tout l'historique** de l'avoir, dans chaque patrimoine concerné, et s'inscrit au journal de chacun.
- La demande de partage montre la **répartition complète** avant l'envoi, au lieu d'un simple complément à 100 % : si le reste appartient à quelqu'un sans compte Vigie, il suffit de baisser la part proposée.
- Avoirs : filtre **Seulement les avoirs partagés** et répartition sur chaque ligne (« Vous 70 % · Léa 30 % ») ; sur téléphone, la colonne des montants ne réduit plus le nom de l'avoir.

### Version 1.3.0 : crypto-actifs suivis par adresse blockchain

- Dans un avoir de la catégorie Crypto-actifs, le **crypto-actif se choisit dans une liste déroulante**, puis le suivi : **adresse blockchain**, **quantité** ou **valeur à la main**.
- **Par adresse** (BTC, ETH, USDC, USDT, SOL, LTC, DOGE, XRP) : Vigie récupère la quantité à l'adresse et la valorise au cours du jour (CoinGecko), dès l'enregistrement puis toutes les 6 heures ; **par quantité** (ADA, DOT, BNB…) : la quantité saisie est valorisée de la même façon.
- Détail de l'avoir : quantité, cours, dernière actualisation, lien vers l'explorateur et bouton **Actualiser maintenant** ; la saisie manuelle de valeur est remplacée par le calcul automatique. Liste des avoirs : « Suivi auto » et quantité détenue ; Mise à jour rapide : ligne calculée.
- Administrateur : **Réglages → Sécurité → Services externes : crypto-actifs** pour couper ces échanges ; clé CoinGecko facultative (`COINGECKO_API_KEY`) si la limite gratuite est atteinte.
- Les suivis crypto sont inclus dans l'export JSON et restaurés avec lui.

### Version 1.2.0 : renvoyer l'e-mail d'une demande de partage

- Une demande de partage en attente (ou expirée sans réponse) peut être relancée : bouton **Renvoyer l'e-mail à…** en tête du détail de l'avoir, et **Renvoyer l'e-mail** sur la ligne de la personne dans la section Partage. La relance renvoie l'e-mail avec le lien vers les Avoirs du destinataire et redonne **7 jours** pour répondre ; une demande expirée redevient en attente.
- La fiche du partage indique pour la demande : date et heure d'envoi, puis « par e-mail », « sans e-mail » (destinataire sans adresse ou envoi d'e-mails non configuré) ou « e-mail renvoyé le … à … (n envois) ».
- Garde-fous : seul le titulaire relance ; pas deux e-mails dans la même minute ; une demande acceptée, refusée ou retirée ne se relance pas (proposez un nouveau partage) ; un message clair si l'envoi d'e-mails n'est pas configuré ou si la personne n'a pas d'adresse. Chaque relance est inscrite au journal.

### Version 1.1.2 : état du partage détaillé, mise à jour automatique de l'application

- En tête du détail d'un avoir partagé, une fiche par partage indique **avec qui** et la quote-part, l'**état** (approuvé, en attente de validation, refusé, expiré) avec **sa date et son heure**, et la **date et l'heure de la demande** (et si un e-mail a été envoyé). Chez le destinataire : partagé par qui, votre part, la date et l'heure de la demande reçue et de votre accord. Les mêmes dates et heures figurent dans la section Partage et dans le bandeau des demandes reçues.
- Quand le bouton **Partager** ne peut pas s'afficher, la raison est écrite à sa place : compte en lecture seule (le partage demande le rôle Utilisateur) ou avoir clôturé.
- **Mise à jour automatique de l'interface** : l'application installée, souvent laissée ouverte en arrière-plan, se recharge d'elle-même quand Vigie a été mis à jour sur le serveur, au lieu de garder l'ancienne interface.

### Version 1.1.1 : le détail d'un avoir s'ouvre en haut

- Sur téléphone (et parfois sur ordinateur), le détail d'un avoir s'ouvrait déjà défilé jusqu'au champ « Nouvelle valeur » : le nom, la valeur, l'état du partage et le bouton **Partager ce bien** étaient cachés au-dessus, surtout pour un bien immobilier. Le détail s'ouvre désormais toujours en haut, et le clavier ne s'ouvre plus tout seul.

### Version 1.1.0 : « Rester connecté » et version au-dessus du nom

- **Rester connecté sur cet appareil** : nouvelle case sur l'écran de connexion, dans le navigateur comme dans l'application installée (PWA), où elle est cochée par défaut. Ailleurs, Vigie retient le dernier choix fait sur l'appareil.
  - Case cochée : la connexion est mémorisée **30 jours sans utilisation** et se prolonge à chaque usage ; plus besoin de se reconnecter à chaque ouverture de l'application. La double authentification reste demandée à la connexion.
  - Case décochée : comme avant, la connexion se ferme avec le navigateur ou après le délai d'inactivité.
  - **Réglages → Sécurité** (administrateur) : durée de « Rester connecté » de 1 à 365 jours, ou 0 pour retirer la case ; les connexions déjà mémorisées repassent alors au délai d'inactivité ordinaire. Fichier de configuration : `SESSION_REMEMBER_DAYS`.
  - **Mon compte → Sessions ouvertes** signale les connexions mémorisées et leur échéance ; « Fermer » ou « Fermer les autres sessions » les arrête comme les autres.
- Le **numéro de version** s'affiche désormais au-dessus du nom, en bas à gauche.

### Version 1.0.2 : bouton Partager en tête du détail

- Le bouton **Partager ce bien** (immobilier) ou **Partager cet avoir** apparaît désormais en tête du détail d'un avoir, juste sous sa valeur, à côté de l'état du partage. Plus besoin de faire défiler jusqu'à la section Partage, toujours présente plus bas avec le détail des demandes.

### Version 1.0.1 : état du partage en tête du détail d'un avoir

- Le détail d'un avoir affiche, juste sous sa valeur, l'état de son partage, sans avoir à faire défiler : **Partagé avec… (part) · approuvé le…**, **En attente de validation par… · proposé le…**, **Partage refusé par… le…** ou demande expirée ; chez le destinataire, **Partagé par… · votre part · approuvé le…**. Un clic mène à la section Partage.

### Version 1.0.0 : première version stable

- **Vigie Patrimoine passe en 1.0.0.** Cette version reprend tout le contenu de la 0.11.0, sans changement fonctionnel ni migration supplémentaire : un patrimoine par compte, rôles Utilisateur, Administrateur et Lecture seule, partage de tout avoir avec approbation, prêts et crédits à échéancier, immobilier et plus-values latentes, établissements et logos en couleur, e-mails, double authentification, sauvegardes.
- La numérotation suit désormais le format **majeure.mineure.correctif** : une correction donnera 1.0.1, une nouvelle fonction 1.1.0.
- Image Docker : `ghcr.io/ajilis/vigie:1.0.0`. Étiquette Git et release GitHub : `vigie-v1.0.0`.

### Nouveautés de la version 0.11.0 : chacun son patrimoine, partout

- **Rôles clarifiés** : **Utilisateur** (gère son propre patrimoine ; c'est désormais le rôle proposé par défaut quand on invite ou ajoute quelqu'un), **Administrateur** (son patrimoine, plus les comptes et le serveur) et **Lecture seule** (consulte les avoirs que d'autres comptes lui partagent). L'ancien rôle « Éditeur » s'appelle désormais **Utilisateur**, sans changement de droits sur son patrimoine.
- **Catégories et allocation cible propres à chaque compte.** Renommer une catégorie ou changer sa cible n'a plus d'effet sur les autres comptes. À la mise à jour, chaque compte reçoit une copie des catégories existantes (avec les cibles qu'il voyait) et ses avoirs y sont rangés. Un nouveau compte reçoit les 13 catégories par défaut. Un avoir reçu en partage se range dans votre catégorie de même nom.
- **Délai de rappel** « à actualiser » réglable par chaque compte (Réglages → Général). La **devise de référence** reste commune au serveur et choisie par l'administrateur.
- **Taux de change** : toujours communs. Chacun peut récupérer les taux de la BCE ; seul l'administrateur saisit ou supprime un taux à la main.
- **Mon journal** dans **Mon compte** : vos connexions et vos modifications. Le **Journal** de l'administrateur ne montre plus les noms d'avoirs ni les montants des autres comptes, et la page Établissements ne liste que ses propres établissements.
- **Restaurer mon export** (Réglages → Données) pour chaque compte : ne remplace que ses avoirs, ses catégories, ses titulaires et son rappel, jamais ceux des autres comptes. Les identifiants sont renumérotés ; les partages acceptés vers des comptes présents sont restaurés.
- **Supprimer un compte qui a des avoirs** est possible : après une seconde confirmation indiquant le nombre d'avoirs, ils sont supprimés avec lui (valeurs, échéanciers, partages). Ses parts reçues en partage sont rendues à leurs titulaires.
- Textes alignés partout : page Utilisateurs, description des rôles, e-mail d'invitation, tableau de bord d'un compte en lecture seule.

### Nouveautés de la version 0.10.0 : partage de tout avoir, sans menu dédié

- Le menu **Partages immobiliers** disparaît. Le partage se gère **depuis l'avoir lui-même**, et il n'est plus réservé à l'immobilier : compte joint, livret, assurance-vie, bourse, crédit… tout avoir se partage avec un autre compte du serveur.
- Le détail de chaque avoir a une section **Partage** : **Partagé** oui ou non (ou « Pas encore : en attente de l'accord de… »), votre quote-part, et pour chaque personne la part proposée, la **date de la proposition**, l'envoi de l'e-mail et l'état : **Approuvé le…**, **En attente de son accord** (avec la date d'expiration), **Refusé le…** ou **Expiré**. Les partages terminés restent consultables dans **Partages précédents**.
- La liste des Avoirs affiche une étiquette sur les avoirs concernés : **Partagé, approuvé**, **Partage en attente d'accord**, **Partage refusé** ; chez le destinataire, **Partagé par…**.
- Les **demandes reçues** s'affichent en bandeau **en haut des Avoirs et du tableau de bord**, avec le nom de l'avoir, sa catégorie, la part proposée et sa valeur du jour, et les boutons **Accepter** et **Refuser**. L'e-mail de proposition y mène ; les liens des anciens e-mails aussi.
- **L'e-mail devient facultatif** : un compte sans adresse, ou un serveur sans SMTP, reçoit la demande dans Vigie à sa prochaine connexion.
- **Quote-part du titulaire** : une part proposée par défaut à 50 % pour un avoir détenu à 100 %. À l'acceptation, votre part est réduite d'autant (100 % → 50 %) et vous est **rendue** si le partage prend fin. Pour un bien en indivision déjà déclaré à 60 %, le complément de 40 % est proposé sans toucher à votre part. Le formulaire d'un avoir non immobilier a un champ **Votre quote-part (%)**.
- Migration automatique : les partages immobiliers existants, acceptés ou non, sont repris tels quels. L'export JSON inclut les quote-parts et les partages acceptés de tous les avoirs ; les exports des versions précédentes restent importables.

### Nouveautés de la version 0.9.11 : point des milliers

- Les montants s'affichent avec un **point comme séparateur de milliers** : 12.500,50 € au lieu de 12 500,50 €. Le changement vaut pour le tableau de bord, les avoirs, la mise à jour rapide, le tableau d'amortissement, les pourcentages, les taux de change, la taille des sauvegardes, le journal et les notes d'estimation immobilière.
- À la saisie, **« 12.500 » vaut douze mille cinq cents** (et non 12,50 €). « 12.500,50 », « 12 500,50 » et « 12,500.50 » restent acceptés ; « 12,5 », « 12.5 » et « 0.500 » restent des décimales. Un montant affiché par Vigie, copié puis collé, est relu à l'identique, y compris un montant négatif.
- Les **exports CSV** ne changent pas : nombres sans séparateur de milliers, virgule décimale, pour être lus tels quels par Excel ou LibreOffice.

### Nouveautés de la version 0.9.10 : pastilles lisibles, logo complet dans le détail

- Une **pastille d'établissement** n'affiche plus qu'une image à peu près carrée. Les logos horizontaux de Wikidata (nom de la marque écrit en long) devenaient un trait illisible dans 24 à 36 pixels : la pastille prend désormais l'icône carrée d'OpenFinTech ou du site officiel, et à défaut le monogramme.
- Le **logo complet** horizontal est conservé à part. Il s'affiche, sur fond blanc pour rester lisible en thème sombre, dans le **détail d'un avoir** (ligne Établissement) et sur la page **Réglages → Établissements**, avec sa taille et sa provenance.
- Les logos horizontaux enregistrés comme pastille par les versions 0.9.0 à 0.9.9 sont oubliés par la migration et recherchés de nouveau peu après le démarrage. Les autres logos sont complétés une fois par leur logo complet, sans action de votre part.
- Si un établissement n'a qu'un logo horizontal, la page Établissements l'indique : ajoutez une image carrée pour sa pastille.

### Nouveauté 0.9.9 : plus-values latentes multi-actifs

Pour les actifs non immobiliers éligibles (or, métaux précieux, cryptomonnaies, bourse et autres placements), renseignez facultativement le **prix de revient total** et la **date d'acquisition** dans la fiche de l'avoir. Vigie affiche le gain ou la perte latent(e) brut(e) dans le détail de l'avoir et dans une synthèse sur la page **Avoirs**. Les montants sont inclus dans les exports CSV et les sauvegardes/restaurations JSON. L'immobilier conserve son calcul par quote-part.

Les résultats restent indicatifs : aucun calcul fiscal, aucun mouvement d'achat/vente, et aucun prix de revient supposé pour les anciens avoirs.

### Nouveautés des versions 0.9.0 à 0.9.8

#### Annuaire d'établissements en ligne et Réglages en onglets (0.9.0 à 0.9.2)

- Les suggestions du champ **Établissement** s'enrichissent en direct depuis trois sources ouvertes : **OpenFinTech** (fournisseurs actifs en France, liste mise à jour chaque jour et vérifiée par empreinte SHA-256), **Wikidata** (recherche dès 3 lettres, entités financières uniquement) et le **registre public des entreprises** (API Recherche d'entreprises, activités financières, codes NAF 64 à 66). Ce registre ne garantit pas qu'un établissement soit agréé.
- Les logos viennent d'OpenFinTech, de Wikidata (Wikimedia Commons), puis du site officiel. Seul le texte recherché est envoyé à ces services, jamais vos avoirs ni vos montants. Les résultats sont gardés en base et servent si une source est indisponible. `INSTITUTION_CATALOGUE=false` coupe ces requêtes.
- **Réglages en onglets** : Général, Titulaires, Devises, Établissements, Données, E-mails et Sécurité, chacun accessible directement (par exemple `#/reglages/etablissements`).

#### Immobilier : achat, quote-part, estimation et plus-value (0.9.3 à 0.9.7)

- **Valeur d'achat** et **date d'achat** distinctes de la **valeur actuelle** ; **plus-value latente brute** affichée (sans frais, travaux, crédit ni fiscalité).
- **Quote-part de propriété** de 0,01 % à 100 % : vous saisissez la valeur du bien entier, le patrimoine compte votre part.
- **Estimation sur demande** (bouton « Estimer » à côté de la valeur actuelle), à partir des ventes DVF via le service tiers **GeoRegistry**. L'adresse, le type, la surface et l'état du bien ne lui sont transmis que lorsque vous cliquez. Le résultat (valeur, fourchette, ventes comparables) remplit la valeur actuelle et un compte rendu s'ajoute aux notes ; rien n'est enregistré avant « Enregistrer ».
- Les versions 0.9.5 et 0.9.6 expliquent précisément un échec d'estimation (adresse non reconnue, service limité, réponse inattendue) et lisent correctement les ventes du fournisseur.

#### Sécurité modifiable dans Vigie (0.9.4)

- **Réglages → Sécurité** : délai d'inactivité, durée des sessions, seuil et durée du blocage, double authentification obligatoire, logos et service de secours se règlent par un administrateur, après confirmation de son mot de passe. Ces valeurs, enregistrées en base, priment sur `vigie.env`. La double authentification imposée par le formulaire Runtipi ou par `vigie.env` ne peut pas être retirée depuis Vigie.

#### Un patrimoine par compte, partage d'un bien immobilier (0.9.8)

- **Changement important :** chaque avoir appartient désormais au **compte Vigie qui l'a créé**. Tableau de bord, avoirs, historique et exports sont personnels. À la mise à jour vers 0.9.8, tous les avoirs existants ont été attribués au **premier administrateur** : les autres comptes (par exemple un conjoint en lecture seule) ne voient plus ce patrimoine.
- **Partager ce bien** : le propriétaire d'un bien immobilier propose une quote-part à un autre compte du serveur ayant une adresse e-mail. Le destinataire reçoit un e-mail, puis accepte ou refuse dans **Partages immobiliers** ; le bien apparaît alors dans son patrimoine pour sa part, en lecture seule. La proposition expire après 7 jours et le partage est révocable. Depuis 0.10.0, le partage concerne tous les avoirs et se gère depuis l'avoir (voir plus haut).
- La **restauration d'un export JSON** est refusée si d'autres comptes ont des avoirs : utilisez alors les sauvegardes du serveur.

### Nouveautés de la version 0.8.0 : e-mails, invitations et mot de passe oublié

#### Envoi d'e-mails (Réglages → Envoi d'e-mails, administrateurs)

- Renseignez le **serveur SMTP** de votre messagerie ou de votre hébergeur : serveur, port, sécurité (**STARTTLS** sur le port 587, **SSL/TLS** sur le port 465, ou **aucune** pour un relais de votre réseau local), identifiant, mot de passe, adresse et nom d'expédition.
- **Préréglages** : en choisissant smtp.gmail.com, smtp.mail.me.com (iCloud), ssl0.ovh.net, smtp.free.fr, smtp.orange.fr, smtp.sfr.fr ou smtp-relay.brevo.com, le port et la sécurité se remplissent et un conseil s'affiche (Gmail et iCloud exigent un **mot de passe d'application**).
- **Envoyer un e-mail de test** avant même d'enregistrer. En cas d'échec, Vigie explique la cause : serveur introuvable, port bloqué, mauvais mode de sécurité, certificat refusé, identifiant ou mot de passe refusé, expéditeur non autorisé.
- **Adresse de Vigie dans les liens** : l'adresse qu'ouvriront vos invités, par exemple `https://patrimoine.exemple.fr` (Cloudflare Tunnel). Les liens des e-mails utilisent toujours cette adresse enregistrée, jamais celle de la requête.
- Le mot de passe SMTP est **chiffré dans la base** avec le secret de l'application et n'est jamais réaffiché.

#### Invitations par e-mail (Utilisateurs → Inviter par e-mail)

- Indiquez l'adresse, éventuellement le prénom et le nom, et le rôle. La personne reçoit un e-mail avec le bouton **Créer mon compte** : elle choisit son nom d'utilisateur et son mot de passe, puis arrive directement connectée (et active la double authentification si elle est obligatoire).
- Le lien est **valable 7 jours et ne sert qu'une fois**. Les **invitations en attente** sont listées : renvoyer l'e-mail, créer un nouveau lien (l'ancien cesse de fonctionner) ou annuler.
- Sans serveur SMTP, ou pour passer par une messagerie instantanée, créez un **lien à transmettre vous-même**.
- « Ajouter directement » (avec un mot de passe provisoire) reste possible.

#### Mot de passe oublié

- Lien **« Mot de passe oublié ? »** sur l'écran de connexion, dès que l'envoi d'e-mails est configuré : l'utilisateur indique son nom d'utilisateur ou son adresse et reçoit un lien **valable 1 heure, à usage unique**. Une nouvelle demande remplace le lien précédent.
- Protections : réponse identique que le compte existe ou non, 5 demandes au plus par adresse IP et par quart d'heure, une demande par minute et par compte, rien n'est envoyé à un compte désactivé. Après le changement, **toutes les sessions sont fermées** et un **e-mail d'avis** est envoyé. La double authentification reste demandée à la connexion.
- **Adresse e-mail des utilisateurs** : dans Mon compte (le mot de passe actuel est demandé pour la changer) et dans la gestion des utilisateurs. L'administrateur peut aussi **envoyer un lien de réinitialisation** à un utilisateur.

Le conteneur doit pouvoir joindre votre serveur SMTP. Beaucoup de fournisseurs d'accès bloquent le port 25 vers Internet : préférez 587 ou 465.

### Nouveautés de la version 0.7.0 : logos des établissements

- **Logos en couleur pour presque tout le catalogue.** Vigie ne fournit toujours aucun logo : votre serveur récupère l'icône publiée par le site officiel de chaque établissement. La recherche est plus complète (icônes d'application déclarées dans le manifeste du site, apple-touch-icon, tuile Windows, icônes intégrées à la page, favicon) et Vigie garde la plus nette d'après ses dimensions réelles.
- **Dernier recours : service d'icônes de Google.** Certains sites bloquent les serveurs ou n'offrent qu'une icône de 16 px. Dans ce cas, Vigie demande l'icône du site au service d'icônes de Google, qui ne reçoit que le nom de domaine de l'établissement (par exemple `www.revolut.com`), jamais vos données. Pour l'interdire : `INSTITUTION_LOGOS_FALLBACK=false` dans `data/config/vigie.env`.
- **Préchargement** : les logos des 72 établissements du catalogue sont recherchés peu après le démarrage puis chaque jour, pour s'afficher immédiatement partout, y compris dans les suggestions du champ Établissement. Les logos des versions précédentes sont améliorés automatiquement.
- **Nouvelle page Réglages → Logos des établissements** (administrateurs) : état de chaque logo (officiel avec sa taille et sa provenance, image personnelle, introuvable), filtres « Mes établissements » et « Sans logo », recherche d'un logo à la demande, et recherche de tous les logos manquants avec progression.
- **Image personnelle** pour n'importe quel établissement, y compris un établissement absent du catalogue (« Banque du village », une SCI, un notaire) : PNG, JPEG, WebP ou SVG, réduite à 256 px par le navigateur avant l'envoi. Elle remplace le logo récupéré pour tous les utilisateurs et est incluse dans l'export JSON et la restauration.

Mesure faite depuis un serveur GitHub (hors de France) : 71 logos trouvés sur 72, dont 57 d'au moins 96 px. Quelques établissements ne publient qu'une petite icône (16 à 48 px) ; l'image personnelle permet d'en mettre une plus nette.

### Nouveautés de la version 0.6.0 : prêts et crédits à échéancier

- **Nouvelle catégorie « Prêts accordés »** : l'argent prêté à un proche ou à une société (prêt familial, compte courant d'associé) est un actif, compté dans le patrimoine et classé « bloqué ». Elle est ajoutée aux installations existantes, juste avant « Autres actifs », sauf si vous aviez déjà une catégorie de prêts ou de créances.
- **Échéancier automatique** : pour un prêt accordé ou un crédit (immobilier, auto, consommation), choisissez **Échéancier automatique** au lieu de **Saisie manuelle** et indiquez le montant, le taux annuel, la durée en mois et la date du versement (ou du déblocage). Vigie calcule seul, chaque mois, le capital restant : plus aucune valeur à saisir.
  - **Mensualités constantes** : la même somme chaque mois, arrondie au centime comme sur un tableau bancaire ; la dernière échéance solde les arrondis.
  - **In fine** : seuls les intérêts sont versés chaque mois, le capital est remboursé en une fois à la fin.
  - Taux à 0 % accepté (prêt familial sans intérêts).
- **Aperçu immédiat** pendant la saisie : mensualité, capital restant aujourd'hui, nombre d'échéances passées, dernière échéance et coût total des intérêts.
- **Panneau Échéancier** dans le détail de l'avoir : progression du remboursement, prochaine échéance (part d'intérêts et de capital), intérêts perçus ou payés à ce jour, et **tableau d'amortissement** complet (lignes passées grisées, prochaine échéance en évidence).
- **Partout dans Vigie** : la courbe, l'historique, le tableau de bord, les variations et l'export CSV de l'historique reprennent les valeurs calculées. Un avoir à échéancier n'est jamais signalé « à actualiser » et s'affiche sans champ dans la mise à jour rapide.
- **Remboursement anticipé ou renégociation** : modifiez l'échéancier avec le capital restant, la date de reprise et la durée restante. Les valeurs calculées jusque-là restent dans l'historique.
- **Retour en saisie manuelle** à tout moment, et **clôture** : les valeurs calculées jusqu'à cette date sont enregistrées, rien ne disparaît.
- Les échéanciers sont inclus dans l'**export JSON** et la **restauration**.

Limites : le calcul ne tient pas compte de l'assurance emprunteur, des frais, des différés d'amortissement ni des taux variables. Dans ces cas, passez en saisie manuelle et reportez le capital restant de votre tableau bancaire.

### Nouveautés de la version 0.5.0 : établissements et logos

- **Suggestions dès la 3e lettre** dans le champ **Établissement** d'un avoir : vos établissements déjà utilisés d'abord, puis un catalogue de 73 établissements (banques, banques en ligne, néobanques, courtiers, assureurs et plateformes d'assurance-vie, gestion pilotée, épargne salariale, crypto, SCPI, métaux précieux). La recherche ignore les accents et les majuscules et reconnaît les anciens noms ou abréviations : « bourso » propose BoursoBank, « lyonnais » propose LCL. Choix à la souris, au doigt ou au clavier (flèches, Entrée, Échap). La saisie libre reste possible pour un établissement absent de la liste.
- **Pastille d'établissement** dans chaque avoir, le panneau d'un avoir, la mise à jour rapide et la répartition « Actifs par établissement » du tableau de bord.
- **Logos** : aucun logo n'est fourni avec Vigie. Pour un établissement du catalogue, votre serveur récupère l'icône publiée par son site officiel (adresse fixée dans le catalogue, jamais une adresse saisie) et la conserve dans la base. Sinon, ou si la récupération échoue, un **monogramme coloré** (initiales) s'affiche. Les logos manquants sont réessayés automatiquement après quelques jours, ou tout de suite depuis **Réglages → Sécurité du serveur**.
- **Confidentialité** : la récupération d'un logo est une simple requête vers le site public de l'établissement, sans aucune donnée personnelle. Pour qu'aucune connexion sortante ne soit faite, mettre `INSTITUTION_LOGOS=false` dans `data/config/vigie.env` puis redémarrer : seuls les monogrammes s'affichent.

### Nouveautés de la version 0.4.0 : application installable (PWA)

Vigie s'installe comme une application sur téléphone, tablette et ordinateur : icône sur l'écran d'accueil ou dans le menu des applications, ouverture dans sa propre fenêtre sans barre d'adresse, raccourcis **Mise à jour rapide** et **Avoirs** (appui long sur l'icône).

**Condition : une adresse HTTPS.** Les navigateurs n'autorisent l'installation qu'en connexion sécurisée. Utilisez l'adresse Cloudflare Tunnel (par exemple `https://patrimoine.exemple.fr`). Par l'adresse locale `http://IP_DU_SERVEUR:8289`, Vigie reste utilisable normalement dans le navigateur, sans installation.

| Appareil | Installation |
| --- | --- |
| Android (Chrome, Edge, Samsung Internet) | Bouton **Installer Vigie** dans **Mon compte**, ou menu ⋮ → **Installer l'application** |
| iPhone, iPad | Dans **Safari** : **Partager** → **Sur l'écran d'accueil** → **Ajouter** |
| Ordinateur (Chrome, Edge) | Bouton **Installer** de la barre d'adresse, ou **Installer Vigie** dans Mon compte |
| Mac (Safari) | Menu **Fichier** → **Ajouter au Dock** |

**Confidentialité.** Le service worker ne met en cache que l'interface (page, styles, scripts, polices, icônes). Les données de patrimoine, les exports et les sauvegardes ne sont jamais stockés sur l'appareil : sans connexion au serveur, Vigie affiche un écran « hors ligne » et se reconnecte automatiquement dès que le serveur répond.

**Cloudflare Access.** Si l'adresse publique est protégée par Cloudflare Access, le manifeste est demandé avec les cookies de session (`crossorigin="use-credentials"`) : connectez-vous une première fois dans le navigateur avant d'installer.

### Nouveautés de la version 0.3.0

- **Un pictogramme par catégorie**, choisi parmi 22 (portefeuille, carte, banque, espèces, tirelire, assurance, protection, bourse, retraite, entreprise, résidence, immeuble, crypto-actif, lingots, objets de valeur, véhicule, œuvre d'art, forêt et terres, autre, prêt immobilier, crédit, prêt entre proches). Il apparaît dans le tableau de bord, la liste des avoirs, la mise à jour rapide, le détail d'un avoir et les rappels. Les catégories existantes reçoivent automatiquement le pictogramme correspondant à leur nom ; il se change dans **Catégories → Modifier**.
- **Pictogrammes d'interface** : chiffres clés, niveaux de liquidité (disponible, court terme, bloqué), titres de sections, boutons, étiquettes (à actualiser, clôturé, taux manquant), rôles, actions du journal et messages de confirmation.
- **Initiales** des titulaires et des utilisateurs, et pictogramme d'établissement ou de devise dans les répartitions.

### Nouveautés de la version 0.2.0

- **Bouton « Modifier » d'un avoir corrigé.** Toutes les fenêtres ouvertes depuis une autre fenêtre s'affichent désormais : formulaire de modification, confirmations de clôture et de suppression, codes de secours après l'activation de la double authentification, gestion d'un utilisateur.
- **Titulaire en liste déroulante**, avec l'option « Nouveau titulaire… ». La liste se gère dans **Réglages → Titulaires** : ajouter, renommer (tous les avoirs suivent), fusionner deux titulaires en choisissant un nom existant, supprimer un titulaire inutilisé.
- **Prénom et nom** dans Mon compte, à l'installation et dans la gestion des utilisateurs. Les comptes existants sont repris automatiquement (« Alex Martin » devient Alex / Martin).
- **Interface responsive de 320 px à l'écran large**, vérifiée écran par écran : menu repliable sur téléphone et tablette, tableaux affichés en cartes, champs à 16 px (pas de zoom automatique sur iPhone), boutons de 44 px.

La mise à jour applique une migration additive de la base : aucune donnée n'est supprimée.

## Installation

1. Dans **Runtipi → Settings → App Stores**, actualiser `https://github.com/Ajilis/runtipi-appstore`.
2. Installer **Vigie Patrimoine**. Le port local est **8289**. Le secret est généré par Runtipi. Cocher **Double authentification obligatoire** si Vigie sera accessible par Cloudflare Tunnel.
3. Laisser l'adresse d'écoute à `0.0.0.0` pour l'accès local et par le tunnel.
4. Ouvrir **`http://IP_DU_SERVEUR:8289` depuis le réseau local** et créer le compte administrateur.
5. Dans Cloudflare Tunnel, créer un *Public Hostname* (par exemple `patrimoine.exemple.fr`) vers le service HTTP `http://IP_DU_SERVEUR:8289`, ou `http://127.0.0.1:8289` si `cloudflared` tourne sur le serveur en réseau hôte. Ne pas renseigner l'option « HTTP Host Header ».

Aucune exposition par domaine ni exposition locale Traefik n'est proposée (`exposable: false`) : le port est publié directement par Docker et le conteneur n'est pas relié au réseau de Traefik. **Ne pas ouvrir le port 8289 sur la box.** Pour une protection supplémentaire, placer le nom de domaine public derrière Cloudflare Access.

## Données persistantes

Tout est dans le dossier de l'application Runtipi, `APP_DATA_DIR/data/` :

| Dossier | Contenu |
| --- | --- |
| `config/vigie.env` | Fichier de configuration, créé au premier démarrage puis jamais écrasé |
| `db/vigie.sqlite` | Base de données SQLite (avoirs, historique, échéanciers, comptes, invitations, réglages SMTP, journal) |
| `backups/` | Sauvegardes quotidiennes de la base, conservées 30 jours |

## Fichier de configuration

Modifier `APP_DATA_DIR/data/config/vigie.env`, puis redémarrer l'application dans Runtipi. Les réglages de session, de blocage, de double authentification et de logos peuvent aussi être changés dans **Réglages → Sécurité** : ces valeurs, enregistrées en base, priment sur le fichier (sauf la double authentification imposée, qui reste obligatoire).

| Réglage | Par défaut | Rôle |
| --- | --- | --- |
| `SESSION_IDLE_MINUTES` | 120 | Déconnexion après inactivité |
| `SESSION_MAX_HOURS` | 72 | Durée maximale d'une session |
| `SESSION_REMEMBER_DAYS` | 30 | « Rester connecté » : jours sans utilisation avant déconnexion (0 retire la case) |
| `LOGIN_MAX_ATTEMPTS` | 5 | Échecs avant blocage du compte |
| `LOGIN_LOCK_MINUTES` | 15 | Durée du blocage |
| `IP_MAX_FAILURES` | 20 | Échecs tolérés par adresse IP sur 15 min |
| `REQUIRE_2FA` | false | Double authentification obligatoire |
| `SESSION_COOKIE_SECURE` | auto | Cookie `Secure` seulement en HTTPS, pour garder la connexion par `http://IP:8289` |
| `TRUST_CLOUDFLARE_HEADERS` | true | Adresse IP réelle des visiteurs via `CF-Connecting-IP` |
| `ALLOW_SETUP_THROUGH_TUNNEL` | false | Autoriser la création du premier compte via Cloudflare |
| `BACKUP_HOUR` | 3 | Heure de la sauvegarde quotidienne |
| `BACKUP_KEEP_DAYS` | 30 | Durée de conservation (0 désactive) |
| `ECB_RATES_ENABLED` | true | Bouton de récupération des taux BCE |
| `INSTITUTION_CATALOGUE` | true | Suggestions d'établissements enrichies depuis OpenFinTech, Wikidata et le registre public des entreprises (false : catalogue embarqué uniquement, aucune requête vers ces services) |
| `INSTITUTION_LOGOS` | true | Logos des établissements récupérés sur leur site officiel (false : aucune connexion sortante, images personnelles ou monogrammes) |
| `INSTITUTION_LOGOS_FALLBACK` | true | Si le site bloque ou n'offre qu'une petite icône, icône demandée au service d'icônes de Google (seul le nom de domaine de l'établissement est transmis) |
| `CRYPTO_LOOKUPS` | true | Crypto-actifs : soldes lus aux adresses publiques sur des explorateurs publics et cours CoinGecko, toutes les 6 heures (false : aucune requête, valeur saisie à la main) |
| `COINGECKO_API_KEY` | (vide) | Clé de démonstration CoinGecko facultative, envoyée dans l'en-tête `x-cg-demo-api-key` |
| `LOG_LEVEL` | info | Détail des journaux du conteneur |

## Mises à jour et sauvegardes

Les évolutions de la base sont des migrations additives, appliquées automatiquement au démarrage. Avant une mise à jour, faire une sauvegarde Runtipi ou télécharger la dernière sauvegarde depuis **Réglages → Sauvegardes de la base**. Ne jamais changer le secret de l'application après l'installation : les doubles authentifications enregistrées deviendraient illisibles.

Image Docker : `ghcr.io/ajilis/vigie` (amd64 et arm64), construite par GitHub Actions depuis [`sources/vigie`](https://github.com/Ajilis/runtipi-appstore/tree/main/sources/vigie).
