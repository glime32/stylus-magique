# Notes de version

Stylus n'installe une mise à jour que si le numéro `@version` change. Il monte à chaque modification :
le dernier chiffre pour une correction, celui du milieu pour une nouveauté.

## Stylus étude 1.3.15 · Startpage, une seule colonne · 1er janvier 2027

Changé, dans une fenêtre d'au moins 1300 px :
- Les résultats se lisent de haut en bas, sur une seule colonne, la fiche à droite.
- Plus de rond, d'adresse longue ni de « Résultats Google » ; deux lignes de texte par résultat.
- Les onglets Nouvelles, Achats et Cartes sont cachés. Les filtres reviennent quand la souris passe en haut.

## Stylus étude 1.3.14, Stylus magique 1.2.35 et Stylus téléphone 2.2.12 · Les pages ne se recalculent plus en boucle · 30 décembre 2026

Corrigé :
- Deux règles valables sur tous les sites portaient un `:has()` sur `html` : celle qui met en noir une image, une vidéo ou un texte ouverts seuls, et, dans Étude et téléphone, celle du fond noir avant le premier contenu. Chaque élément ajouté dans `body` refaisait le style de toute la page. La première ne regarde plus que les pages sans `lang`, `class`, `id` ni `dir` sur `html`, comme celles du navigateur ; la seconde passe par `body`.
- Mesuré dans un Helium jetable, sans compte, trois ouvertures de chaque côté, version 1.3.13 puis 1.3.14. Recherche Amazon : 10,3 s de calcul de style à l'ouverture, puis 1,9 s ; travail total du processeur, moins 59 %. Accueil d'Amazon : 3,0 s puis 1,2 s, moins 38 %. Page d'une vidéo YouTube : 2,2 s puis 0,8 s de style, sans gain net sur le total. Moodle, Discord et Snapchat, pages publiques : rien de mesurable.
- Même aspect : page qui tarde (quatre cas), image, vidéo et texte seuls restent noirs, et `tools/flash.py --pieges` donne le même résultat avant et après. Pas mesuré dans Stylus ni sur le téléphone.
- Limite : un site dont la balise `html` n'a aucun de ces quatre attributs garde l'ancien coût pour la première règle.

## Stylus étude 1.3.13, Stylus magique 1.2.34 et Stylus téléphone 2.2.11 · voiles blancs au chargement · 30 décembre 2026

Corrigé :
- Sites sans mode sombre : un voile de chargement en dégradé, un fond posé en `::before` ou une zone nommée « progress » restaient blancs, car le style, en déclarant la page sombre, coupe le fond sombre forcé d'Helium. Ce que le style ne repeint pas lui est rendu. Pages piégées fabriquées : 5,0 s de blanc avant, 1,0 s après.
- Université de Montpellier : le panneau des cookies n'est plus blanc.
- Amazon, menu « Compte et listes » : « Identifiez-vous » était écrit en blanc sur jaune. Il est en noir. Étude sur PC seulement.

Reste blanc : un voile dessiné en SVG, et une page dont le script impose le blanc à la balise `html`. Sans fond forcé, par exemple sur un téléphone où il est éteint, les voiles ne changent pas.

Nouveau : `tools/flash.py` filme l'ouverture des pages sur un écran invisible, `tools/avant-apres.py` compare une page avant et après un morceau de CSS. `tools/contraste.py` ne compte plus comme illisibles les textes des sites qui refusent les styles ajoutés.

## Stylus étude 1.3.12 et Stylus téléphone 2.2.10 · Startpage, encart déplié · 30 décembre 2026

Corrigé, dans une fenêtre d'au moins 1300 px (deux colonnes) :
- Encart de droite déplié par « Voir plus » : les résultats de gauche ne s'écartent plus. Ils restent serrés, plié, déplié, puis replié. Les suivants reprennent à deux colonnes sous l'encart.
- Il faut pour ça un petit script qui mesure l'encart. L'extension qui pose Étude dans Helium l'a. Dans Stylus seul, rien ne change : l'encart prend deux lignes, et déplié il écarte toujours les résultats.
- Fausse page : 16 contrôles sur 16 (7 avant), encart court, long, déplié, replié, absent, et avec quatre images au-dessus. 12 ms pour déplier. Pas encore vu sur la vraie page.

## Stylus étude 1.3.11 et Stylus téléphone 2.2.9 · Startpage, barre du haut opaque · 29 décembre 2026

Corrigé :
- Page défilée, les résultats se lisaient à travers la barre du haut. Elle a de nouveau un fond noir plein. Le défaut existait déjà en 1.2.9.
- Fausse page, de 1100 à 1920 px, avec et sans encart, en haut et défilée : la barre est identique au pixel avec et sans les résultats dessous. Pas encore vu sur la vraie page.

## Stylus étude 1.3.10 et Stylus téléphone 2.2.8 · Startpage avec un encart à droite · 29 décembre 2026

Corrigé, dans une fenêtre d'au moins 1300 px (deux colonnes) :
- Avec un encart de Wikipédia, le haut de la colonne de gauche restait vide. Les deux premiers résultats s'y mettent de nouveau. Cause : Startpage pose avant les résultats un bloc de vidéo caché, qui prenait une ligne entière sous l'encart.
- « Voir plus », à cheval sur le bord de l'encart, n'est plus coupé, et « Retours » ne touche plus le cadre.
- Fausse page, avec et sans encart, avec et sans ligne « Résultats pour … » : 22 contrôles sur 22 (17 avant). 200 résultats ajoutés un à un : 146 ms de calcul, 134 avant. Pas encore vu sur la vraie page.

## Stylus étude 1.3.9 et Stylus téléphone 2.2.7 · Instagram sans l'onglet Reels · 29 décembre 2026

Changé :
- Instagram : l'onglet Reels du menu n'apparaît plus, et sa place non plus. Un reel reçu en message et les Reels d'un profil s'ouvrent toujours. La structure du menu vient des essais d'instagram-feed-blocker (licence MIT) ; vu sur une fausse page, pas encore sur la vraie.

## Stylus étude 1.3.8 et Stylus téléphone 2.2.6 · Startpage sans « mode anonyme » · 29 décembre 2026

Changé :
- Startpage : le lien « Consulter en mode anonyme » n'apparaît plus sous les résultats. Sa classe vient d'un relevé de la vraie page du 23 décembre, rubrique web.

## Stylus étude 1.3.7, Stylus magique 1.2.33 et Stylus téléphone 2.2.5 · cookies d'AliExpress, OpenClassrooms · 26 décembre 2026

Corrigé :
- AliExpress : le panneau « Préférences de cookies » n'avait plus de fond, son texte se lisait par-dessus les produits. Il est de nouveau opaque, en sombre. Vu sur la vraie page, sur le PC. Étude et téléphone seulement.
- OpenClassrooms est passé sur openclassrooms.edu : les styles s'y posent aussi. Accueil et liste des cours mesurés avec Étude : 93 textes, aucun sous 4,5 de contraste.

## Lecteur PDF, installateur · 25 décembre 2026

`pdfjs/install.sh` pose la mise à jour qui vérifie la signature du commit (`pdfjs/magique-pdfjs-maj`). Déjà installé avec l'ancien script : relancer la commande du README une fois.
- Dépôt cloné dans `~/.local/share/stylus-magique`, ou celui de `~/Projets` s'il existe.
- Commit sans signature, ou signé par une autre clé : le style ne change pas.

## Stylus étude 1.3.6 et Stylus téléphone 2.2.4 · Startpage, page d'images figée · 24 décembre 2026

Corrigé : dans une fenêtre d'au moins 1300 px, les deux colonnes de Startpage (depuis la 1.3.0) faisaient recalculer toute la page à chaque élément ajouté, même dans Images où elles ne servent pas. Le temps montait bien plus vite que le nombre de vignettes.
- Fausse page, vignettes ajoutées une à une : 200 vignettes, 2 435 ms de calcul avant, 95 ms après (91 ms sans Étude) ; 100 vignettes avant, 862 ms ; 400 après, 387 ms.
- Cause : `main:has(.w-gl) > … > *`. `:has()` ne porte plus que sur `main` ; les règles d'en dessous passent par `@container style()`.
- Même aspect : 9 captures identiques au pixel, de 1100 à 1920 px, fiche, menu et filtres ouverts compris. Rien ne change sur téléphone.

## Stylus étude 1.3.5 et Stylus téléphone 2.2.3 · plus de texte clair sur fond clair · 24 décembre 2026

Corrigé, contraste mesuré au pixel avec le fond sombre forcé d'Helium :
- Amazon : boutons jaunes et orange (panier, achat, lots) et badge vert de réduction, en texte noir comme sur le site. « Ajouter au panier » : 1,39 → 13,61. Helium retournait leur texte en blanc, avec ou sans Étude.
- AliExpress : bande « Des frais d'importation… » en fond sombre. 1,57 → 11,82.
- Même retournement, même remède : « Tout voir » et la rétrospective de Steam, « Ajouter au panier » de GOG, onglets de Minecraft Wiki.
- Fond resté clair sous un texte clair, maintenant sombre : cartes et barre du haut de GeeksforGeeks, étiquettes de la carte de Météo-France, bannière d'OpenClassrooms.
- Sur les pages essayées de ces huit sites, plus aucun texte sous 4,5 sur un fond clair. Le reste ne change pas : 259 693 éléments comparés sur des pages fabriquées, aucun écart. Panier d'Amazon et paiement pas essayés. Amazon n'est corrigé que sur le PC.

Nouveau : `tools/contraste.py` trouve les textes illisibles d'une vraie page.

## Stylus étude 1.3.4 et Stylus téléphone 2.2.2 · Startpage, plus d'écran noir · 24 décembre 2026

Corrigé :
- Startpage repassait au noir complet entre la vérification et les résultats quand sa page commence par un script ou un bloc vide. Le squelette gris reste maintenant jusqu'au premier vrai contenu, et s'efface seul au bout de 15 s. Essayé sur une fausse page : 1,18 s de noir avant, 0 après. Le défaut existait déjà en 1.3.1. Pas vu sur le vrai Startpage, et la recherche elle-même ne va pas plus vite.

## Stylus étude 1.3.3, Stylus magique 1.2.32 et Stylus téléphone 2.2.1 · pages qui bougent, plus légères · 24 décembre 2026

Changé, sans différence à l'écran :
- Certaines règles du genre « tout ce qui est dans un bouton » ou « tout ce qui est dans un indicateur de chargement » faisaient recalculer le style de toute la page à chaque changement de classe, même sur une page sans bouton ni indicateur. Elles passent par une variable héritée et `@container style()`. Concernés : les animations d'Étude (tous les sites), le gabarit des sites sans mode sombre (Magique, Étude et téléphone), Startpage, Amazon et Discord.
- Mesuré dans un Helium jetable, page fabriquée de 8 000 éléments, 200 changements : tous les sites 972 → 20 ms, gabarit 2171 → 14 ms, Startpage 2313 → 47 ms, Amazon 1108 → 16 ms, Discord 3884 → 1679 ms. En échange, le premier affichage de cette grosse page prend jusqu'à 18 ms de plus.
- Aspect : 289 059 éléments comparés dans des arbres au hasard, aucun écart. Pas vu sur les vrais sites.

Nouveau : `tools/rendu.py` mesure ce coût, trouve les règles chères et compare l'aspect avant et après.

## Stylus étude 1.3.2 et Stylus magique 1.2.31 · variables renommées · 24 décembre 2026

Changé, sans différence à l'écran :
- Les couleurs du thème du PC passent par des variables `--pc-*`, un nom neutre : l'ancien donnait un pseudo que n'importe quel site pouvait lire. Aucun autre changement, `tools/meme-aspect.py` le vérifie.

## Stylus étude 1.3.1 et Stylus magique 1.2.30 · prêts à suivre le thème du PC · 24 décembre 2026

Changé, sans différence à l'écran :
- Chaque couleur d'accent est lue dans une variable `--glime-*`, avec la couleur actuelle en secours : tant que rien ne donne ces variables, les sites sont exactement comme avant. `tools/meme-aspect.py` le vérifie sur toutes les déclarations des trois styles.
- Les violets écrits en dur (Gmail, claude.ai, WhatsApp, Instagram, SoundCloud, barre de Bitwarden…) passent par les mêmes variables. Le fond reste #000, les erreurs et le curseur restent rouges.
- Le téléphone ne suit pas le thème du PC : son fichier n'a pas changé.

Nouveau, allumé le 24 décembre :
- L'extension [Nouvel onglet](https://github.com/glime32/nouvel-onglet-cours) 1.22.0 (`theme-sites.js`) donne aux sites les couleurs écrites par la commande `couleur` : boutons, cadres et traits dans la couleur du thème, liens clairs. Essayée dans un Helium jetable (`tools/essai-couleurs-pc.py`) : les pages ouvertes changent sans recharger, les neuves ont la bonne couleur dès le début.

## Stylus téléphone 2.2.0 · wikis en noir sur l'A54 · 23 décembre 2026

Corrigé (téléphone seulement, pour l'écran OLED) :
- Wikipédia, Wiktionnaire, Wikiversité et les autres wikis de Wikimedia restaient blancs quand ils sont réglés sur « Clair » : le style comptait sur le fond sombre forcé d'Helium, qui n'est pas garanti sur le téléphone. Ils sont maintenant en noir pur, texte gris clair. Les schémas noirs sur fond transparent gardent un fond clair, sinon ils disparaîtraient.
- Minecraft Wiki, Mathraining et la version mobile de Fandom : l'habillage noir s'applique aussi à leur thème clair.
- Bandeaux du haut restés blancs : forum d'Arch Linux, CodeChef, Webtoons, Stack Overflow et ses voisins.
- Vu sur un écran simulé de la taille de l'A54, pas encore sur le téléphone. Pas revus, faute de réponse pendant l'essai : Webtoons, le menu du forum d'Arch Linux et les initiales de Mathraining.

Nouveau :
- `tools/noir.py` mesure la part de noir, de gris et de clair d'une liste de sites publics, à la taille de l'A54, sans et avec le style ; `noir-tri.py` classe les résultats, `noir-tout.sh` et `noir-essai.sh` les lancent, `liste-sites.py` fait la liste à partir du style.

## Stylus étude 1.3.0 et Stylus téléphone 2.1.11 · Startpage en deux colonnes, photos d'AliExpress · 23 décembre 2026

Nouveau, Startpage sur une fenêtre d'au moins 1300 px :
- Les résultats sont sur deux colonnes, de gauche à droite puis ligne par ligne. 10 résultats entiers à l'écran au lieu de 5. La fiche, quand il y en a une, prend le haut de la colonne de droite.
- Les filtres et les onglets sont à droite de la barre de recherche, sur deux petites lignes. Les filtres partent quand on descend, les onglets restent.
- Le logo ne prend plus de place, les numéros de page sont au milieu, et le squelette gris a la même forme que la page.
- Plus étroit, rien ne change. Fait d'après la structure de la rubrique « Tout » ; Images, Vidéos et Nouvelles gardent leurs résultats comme avant.

Corrigé, AliExpress :
- Les photos des produits étaient cachées par un voile que le style prenait pour une fenêtre et peignait en noir. Les étoiles et le logo, sombres sur fond noir, sont éclaircis.

## Stylus étude 1.2.11 · Amazon lisible sur PC · 23 décembre 2026

Corrigé (ton choix AZ1a : barres noires, images adoucies) :
- Amazon : le style effaçait la loupe, les flèches et des filtres, et laissait du blanc. Il n'essaie plus de repeindre tout le site : Helium l'assombrit lui-même, et le style répare seulement ce que ce fond abîme. La loupe, les prix rouges et les filtres de gauche se lisent de nouveau, les barres du haut sont noires, les photos sont adoucies à 70 % et reprennent leurs couleurs au survol.
- Vu sur l'accueil et une recherche, sans compte. Pas vu : panier et commande.
- Le téléphone ne change pas.

## Stylus magique 1.2.29, Stylus étude 1.2.10 et Stylus téléphone 2.1.10 · formules de Wikipédia lisibles · 22 décembre 2026

Corrigé :
- Wikipédia réglé sur « Clair » : depuis la version précédente, la page était bien sombre, mais les formules un peu longues, le nom « Wikipédia » et quelques icônes restaient noirs sur noir. Helium n'éclaircit que les petits dessins. Leurs couleurs sont maintenant posées par le style. Vu dans le vrai Helium, formules courtes, longues et centrées.

## Stylus étude 1.2.9 et Stylus téléphone 2.1.9 · Startpage : bon onglet souligné, plus de trou noir · 22 décembre 2026

Corrigé :
- Startpage : dans Images, Vidéos ou Nouvelles, c'était « Tout » qui restait souligné quand la rubrique n'était pas dans l'adresse. Le trait suit maintenant l'onglet que Startpage écrit lui-même en gras. Si rien ne permet de savoir, rien n'est souligné, jamais le mauvais onglet.
- Startpage : entre l'écran de vérification et les résultats, l'écran repassait au noir une demi-seconde. Le squelette gris reste maintenant jusqu'à l'arrivée de la page.

Changé :
- Startpage : plus de logo Startpage, ni d'icône cadeau devant « Achats ».

Essayé sur des copies de la barre d'onglets et un faux Startpage, avec le vrai Stylus ; pas encore sur la vraie page de résultats, qui n'est pas enregistrée.

## Stylus magique 1.2.28, Stylus étude 1.2.8 et Stylus téléphone 2.1.8 · Wikipédia plus jamais blanc · 22 décembre 2026

Corrigé :
- Wikipédia (et Wiktionnaire, Wikilivres…) réglé sur « Clair » restait blanc avec le style, avec des bandes noires illisibles : le style n'habille que les thèmes sombres de Wikipédia, mais empêchait Helium d'assombrir la page. Elle est maintenant sombre et lisible. Le noir pur du style revient en choisissant « Automatique » ou « Sombre » dans le panneau « Apparence » de Wikipédia.

## Stylus magique 1.2.27, Stylus étude 1.2.7 et Stylus téléphone 2.1.7 · WhatsApp sans la barre de gauche · 22 décembre 2026

Changé :
- WhatsApp Web : la barre d'icônes grise tout à gauche (Discussions, Appels, Actus, Communautés, Paramètres, profil) est cachée. La liste des discussions et les panneaux prennent sa place, sans trait restant. Pour retrouver ces boutons un moment, éteindre le style dans Stylus.

## Stylus magique 1.2.26, Stylus étude 1.2.6 et Stylus téléphone 2.1.6 · moins de blanc, avancement visible · 17 décembre 2026

Corrigé (sites sans mode sombre, dans les trois styles) :
- Les barres et les boutons dessinés avec un dégradé clair (Bootstrap, comme sur paste.fitgirl-repacks.site, et les boutons d'Amazon) restaient blancs, avec un texte gris illisible dessus. Le dégradé est retiré des barres du haut, des menus, des onglets et des boutons ; les icônes dessinées en image de fond restent.
- Le fond gris clair posé par `::before` ou `::after` sur certaines barres du haut (GSMArena) disparaît aussi.
- Les suivis d'avancement (barre de progression, étapes « Commandé, Expédié, En cours de livraison, Livré » d'un colis) ne sont plus effacés : leurs traits, leurs points et leur partie remplie gardent leurs couleurs.

Nouveau (Stylus étude et Stylus téléphone) :
- Tant qu'une page n'a encore rien affiché, son fond est noir au lieu du blanc par défaut : moins de flash blanc entre deux pages.

## Stylus étude 1.2.5 et Stylus téléphone 2.1.5 · squelette de Startpage visible tout de suite · 16 décembre 2026

Corrigé :
- Startpage : sur l'écran « Vérification de votre demande... », le squelette gris attendait 0,15 s puis mettait une demi-seconde à apparaître. La vérification dure environ une seconde, donc souvent on ne voyait qu'un écran noir. Il est là dès le début, sans fondu.
- claude.ai : le bandeau de limite en petite ligne grise (Stylus magique 1.2.25, ton choix OP9a) arrive aussi dans Étude et Téléphone, qui n'avaient pas été refabriqués depuis.

## Stylus magique 1.2.25 · bandeau de limite de claude.ai de nouveau petit · 10 décembre 2026

Corrigé :
- claude.ai : le bandeau « Vous avez utilisé … % de votre limite hebdomadaire » était revenu en grand, parce que le site a changé sa structure. Il redevient une ligne fine en petit texte gris, sans cadre ni bouton « Obtenir plus d'utilisation », avec le ✕ gardé (ton choix OP9a).

## Stylus étude 1.2.4 et Stylus téléphone 2.1.4 · écran de vérification de Startpage · 10 décembre 2026

Corrigé :
- Startpage : l'écran « Vérification de votre demande... » (l'anti-robot de Startpage) n'est plus gris-bleu avec un logo qui clignote. Il est noir, sans logo ni message, avec une fine barre lavande tout en haut qui avance pendant la vérification. À la place des résultats qui vont arriver, un squelette gris très sombre (la barre de recherche, puis des lignes de titres et de texte) apparaît en douceur. La vérification elle-même ne va pas plus vite : c'est un calcul que Startpage demande au navigateur.

## Stylus étude 1.2.3 et Stylus téléphone 2.1.3 · SoundCloud en noir · 10 décembre 2026

Corrigé :
- SoundCloud : la nouvelle page d'accueil (« Your likes », « More of what you like », « Mixed for… », et la colonne « Hey …, you got … plays ») est dessinée dans des cadres à part, aux fonds gris (#121212, #212121, #272727). Ces fonds passent au noir. Les cases de statistiques (Plays, Likes, Comments) gardent un fin bord gris pour rester lisibles. Stylus magique ne change pas.

## 1.2.24, Stylus étude 1.2.2 et Stylus téléphone 2.1.2 · barre de Bitwarden en noir · 10 décembre 2026

Corrigé :
- La petite barre de Bitwarden (« Identifiant enregistré », « Enregistrer l'identifiant ? ») n'est plus un rectangle gris clair : elle devient noire, texte blanc, avec un bord violet #61008A de 2 px qui suit ses coins arrondis. Son intérieur appartient à l'extension, donc le style ne peut que filtrer le cadre entier (contraste fort) : il faut mettre le thème **Sombre** dans Bitwarden (Paramètres → Apparence → Thème), sinon la barre reste claire.

## Stylus étude 1.2.1 et Stylus téléphone 2.1.1 · onglet actif de Startpage · 9 décembre 2026

Corrigé :
- Startpage : l'onglet en cours (Tout, Images, Vidéos, Nouvelles) est de nouveau souligné en lavande, les autres sont gris. Il est deviné d'après l'adresse de la page (`cat=images`, `cat=video`, `cat=news`, sinon Tout) : si Startpage ne met pas la rubrique dans l'adresse, c'est « Tout » qui est souligné.

## Stylus étude 1.2.0 et Stylus téléphone 2.1.0 · Startpage et 76 sites de plus · 9 décembre 2026

Nouveau :
- Startpage en noir, sur mesure : une seule boîte de recherche arrondie, onglets (Tout, Images…) et filtres à plat, sans cadre.
- 76 sites passent en noir avec le texte gris et les liens lavande d'Étude : les sites fréquents de l'historique qu'Étude ne touchait pas encore (userstyles.world, icons8, flaticon, tiermaker, Uber Eats, Teams, Cloudflare…), puis des sites utiles probables (unisciel, les-mathematiques.net, cplusplus.com, crates.io, docs.rs, le livre Rust, f-droid, svgrepo, Boursorama, Finary…).
- Dans Étude seulement pour l'instant : la liste est dans `etude/etude.css` (section `etude-sites-en-plus`), et `tools/etude.py` l'ajoute aux sites sans mode sombre. Stylus magique ne change pas.

## 1.2.23, Stylus étude 1.1.22 et Stylus téléphone 2.0.18 · Prose encore plus rapide · 8 décembre 2026

Corrigé :
- Prose : deux règles valables sur tous les sites ne s'appliquent plus sur proseconsult. Celle qui met en noir les pages d'une image, d'une vidéo ou d'un texte seuls (des `:has()` sur `html`), et, dans Stylus étude, celle qui arrête les animations au bout d'un tour (`*::before`, `*::after`). Toutes deux étaient réévaluées à chaque recalcul forcé par ADE. Rien ne change à l'écran sur Prose. Mesuré dans Helium : 1,9 s figé à l'ouverture avant, environ 1,1 s après.

## 1.2.22, Stylus étude 1.1.21 et Stylus téléphone 2.0.17 · Prose ne gèle plus à l'ouverture · 8 décembre 2026

Corrigé :
- Prose (emploi du temps ADE) : à l'ouverture, l'onglet restait figé 4 à 6 secondes. La règle qui met en noir le texte des cours colorés passait par `:has()`, et ADE recalcule la mise en page des centaines de fois en construisant le planning : chaque recalcul réévaluait ce `:has()`. Elle passe maintenant par un sélecteur de frère (`.event ~ * .eventText`), même résultat à l'écran. Mesuré dans Helium : 4,7 s figé avant, 1,9 s après, 0,6 s sans aucun style.

## 1.2.21, Stylus étude 1.1.20 et Stylus téléphone 2.0.16 · barre de Keep noire · 2 décembre 2026

Corrigé :
- Keep : la barre du haut et le champ de recherche étaient redevenus gris. Google a renommé les classes de sa barre (gb_Ta devenu gb_Za, gb_Rd devenu gb_4d). Le style passe maintenant par l'identifiant fixe de la barre (header#gb), qui ne change pas : barre noire, recherche noire bordée de violet.
- Même correction pour la barre Google de Gmail, Drive, Docs, Agenda, Google Actualités et des autres sites Google.

## Stylus étude 1.1.19 et Stylus téléphone 2.0.15 · une accolade en trop · 2 décembre 2026

Corrigé :
- Une accolade fermante en trop depuis Stylus étude 1.1.0 (fin de la section des animations) faisait sauter, dans Stylus, la première règle propre à Étude sur chaque site. Sur YouTube, la colonne de droite et les Shorts restaient visibles. Sur Wikipédia, les docs Python, Moodle et Stack Overflow, le confort de lecture ne s'appliquait pas en entier. Sur ocaml.org, les plaques des logos n'étaient pas adoucies. Sur learn-ocaml, les mots-clés restaient orange. Tout s'applique maintenant.

## 1.2.20, Stylus étude 1.1.18 et Stylus téléphone 2.0.14 · learn-ocaml, deux corrections · 2 décembre 2026

Corrigé :
- learn-ocaml : le nom d'un bouton disparaissait sous le pointeur (calque de survol opaque). Le survol éclaircit maintenant à peine le bouton.
- learn-ocaml : le volet des tutoriels restait jaune ; il passe au noir avec un trait à gauche.

## 1.2.19, Stylus étude 1.1.17 et Stylus téléphone 2.0.13 · learn-ocaml · 2 décembre 2026

Ajouté :
- learn-ocaml (exercices OCaml de la fac) : toute la page passe au noir du style, liste des exercices, barre d'outils, onglets Exercice / Toplevel / Rapport / Détails, énoncé, prélude, toplevel et rapport de note. Seul « Exécuter le code » est violet. L'onglet ouvert a un trait de la couleur des liens. Le curseur de l'éditeur est un bloc rouge fixe, sans clignotement.
- Stylus étude : le code prend des couleurs douces (choix SE1a). Mots-clés lavande, nombres sable, textes entre guillemets vert-gris, commentaires gris en italique, noms en gris clair.

## 1.2.18, Stylus étude 1.1.16 et Stylus téléphone 2.0.12 · cinq sites de plus · 2 décembre 2026

Ajouté :
- Météo-France, Lycamobile et la page d'état de Claude (status.claude.com) n'avaient pas de mode sombre : ils passent au noir comme les autres sites sans mode sombre. Sur status.claude.com, le logo (texte sombre) est inversé pour rester lisible.
- ocaml.org : fond noir pur au lieu de gris foncé, cartes et champ de recherche aux couleurs du style, bouton principal violet, liens dans la couleur des liens. Dans Stylus étude, les plaques blanches des logos sont adoucies comme les images.
- Documentation de Claude Code (code.claude.com) : fond noir pur au lieu de presque noir.

## 1.2.17, Stylus étude 1.1.15 et Stylus téléphone 2.0.11 · claude.ai · 2 décembre 2026

Changé :
- claude.ai : les avis au-dessus de la case de saisie (« Vous avez utilisé 94 % de votre limite hebdomadaire. ») tiennent sur une ligne fine en petit texte gris, sans cadre ni bouton « Obtenir plus d'utilisation ». La croix reste toujours visible, avec une zone de clic de 44 px.

## 1.2.16, Stylus étude 1.1.14 et Stylus téléphone 2.0.10 · chess.com · 2 décembre 2026

Corrigé :
- chess.com : le menu de gauche ouvert dans une fenêtre étroite (avec le ✕) était gris-brun (#2b2826), comme les fenêtres de chess.com qui reprennent sa couleur de fond. Ils sont maintenant noirs.

## 1.2.15, Stylus étude 1.1.13 et Stylus téléphone 2.0.9 · Prose · 1er décembre 2026

Corrigé :
- Prose (emploi du temps) : la carte d'un cours sur laquelle on clique ne devient plus vide. Prose réécrit sa couleur de fond sous une autre forme au clic, et le style la prenait pour une carte colorée : texte noir sur fond noir.

## Stylus étude 1.1.12, 1.2.14 et Stylus téléphone 2.0.8 · Console Claude · 1er décembre 2026

Corrigé :
- La Console Claude (platform.claude.com) n'était pas habillée : fond gris, cartes grises, bouton blanc. Elle reçoit maintenant le même thème que claude.ai, avec qui elle partage ses couleurs : fond noir, bordures discrètes, bouton principal violet.

## 1.2.13, Stylus étude 1.1.11 et Stylus téléphone 2.0.7 · DuckDuckGo sur téléphone, dans les trois styles · 22 novembre 2026

Corrigé :
- La correction de la 2.0.6 (résultats de DuckDuckGo en pleine largeur, sans grand vide sous « France / Date ») est maintenant dans Stylus magique, donc aussi dans Stylus étude et Stylus téléphone : elle marche quel que soit le style allumé sur le téléphone. Elle ne touche que les écrans de moins de 700 px.

## Stylus téléphone 2.0.6 · Résultats de DuckDuckGo · 22 novembre 2026

Corrigé :
- DuckDuckGo sur le téléphone : les résultats prennent toute la largeur de l'écran, avec la marge normale (ils étaient serrés dans les trois quarts de l'écran, avec un grand vide à droite).
- DuckDuckGo sur le téléphone : plus de grand vide entre la ligne « France / Date » et le premier résultat.

## 1.2.12, Stylus étude 1.1.10 et Stylus téléphone 2.0.5 · Bouton CAS de Moodle · 20 novembre 2026

Changé :
- Moodle, page de connexion : dans Stylus magique aussi, le bouton « CAS - Université de Montpellier » passe en violet avec un texte blanc, comme les autres boutons de Moodle (il était rouge, texte presque illisible).

## Stylus étude 1.1.9, 1.2.11 et Stylus téléphone 2.0.4 · Page de connexion de Moodle · 20 novembre 2026

Corrigé :
- Moodle : le lien « Avis relatif aux cookies », sombre sur fond noir, prend la couleur des liens.
- Stylus étude : le bouton « CAS - Université de Montpellier » de la page de connexion de Moodle passe en violet, comme les autres boutons principaux (il restait rouge, texte presque illisible).

## Stylus téléphone 2.0.3, 1.2.10 et Stylus étude 1.1.8 · Recherche d'anime-sama · 20 novembre 2026

Corrigé :
- anime-sama : le champ de recherche avait deux contours (celui du cadre et celui du champ dedans). Il n'en garde qu'un, sur le cadre, en version téléphone comme en version ordinateur.

## Stylus téléphone 2.0.2, 1.2.9 et Stylus étude 1.1.7 · Cinq sites de plus · 20 novembre 2026

Nouveau :
- duck.ai, Supercell (compte et boutique), Uniqlo, Samsung et Pages Jaunes passent en noir avec les couleurs du thème.
- Pages Jaunes : le haut de page jaune (posé sur un ::before ou en !important) passe en noir, son texte redevient lisible.
- Uniqlo : le bandeau d'offre et les onglets Femme/Homme, posés sur la photo claire, ont un fond noir.

## Stylus téléphone 2.0.1, 1.2.8 et Stylus étude 1.1.6 · Le style de l'A54 · 20 novembre 2026

Changé :
- Stylus téléphone devient Stylus étude pour le Galaxy A54, à installer seul (sans Magique ni Étude). Il n'habille plus les pages de Stylus, qui restaient illisibles sur le téléphone, et garde le flash violet au toucher.

Corrigé :
- YouTube version téléphone : le cadre « Votre historique YouTube est désactivé » était gris ; il passe en noir à bord violet.

## Stylus téléphone 1.0.0 · Au doigt · 20 novembre 2026

Nouveau style, à poser à côté de Stylus magique ou de Stylus étude sur un téléphone :
- les polices Gloock (gros titres) et Archivo (petits titres) se téléchargent une fois, le téléphone ne les a pas ;
- au doigt, les boutons ne restent plus soulevés et penchés après un appui : seul l'enfoncement pendant l'appui reste ;
- le flash quand on touche un lien ou un bouton devient violet transparent.

Fabriqué par `tools/telephone.py` à partir de Magique.

## 1.2.7 et Stylus étude 1.1.5 · YouTube sur téléphone · 20 novembre 2026

Corrigé :
- YouTube version téléphone (m.youtube.com) : les barres du haut et du bas, le panneau d'infos et le menu étaient gris très foncé. Ils passent en noir pur, comme sur ordinateur.

## 1.2.6 et Stylus étude 1.1.4 · Adresse Amazon · 20 novembre 2026

Corrigé :
- Amazon : les questions repliables (instructions de livraison, « Avons-nous besoin d'un code d'accès… ») étaient des cadres blancs au texte pâle, presque illisible. Elles passent en noir avec un bord violet (lavande dans Étude) et un texte clair.
- Amazon, passage en caisse et carnet d'adresses : les puces « Maison / Appartement / Entreprise / Autre » et les boutons comme « Ajouter instr. de livraison » prennent l'aspect des boutons du thème, et la puce choisie ressort en violet.

## 1.2.5 et Stylus étude 1.1.3 · J'aime SoundCloud · 15 novembre 2026

Corrigé :
- SoundCloud : un morceau aimé ou republié, un compte suivi ne se voyaient plus (le thème effaçait l'orange de SoundCloud). Le cœur, le nombre et le bord passent en violet clair dans Magique, en lavande dans Étude.

## Keep rapide 1.2.0 · Plus de notes vides · 15 novembre 2026

Corrigé :
- La fenêtre s'ouvrait sur `keep.new`, qui enregistre une note dès qu'elle s'ouvre, même vide : chaque ouverture laissait une note vide. Le style remplit maintenant la fenêtre avec la zone « Créer une note… » du haut de Keep, qui ne crée une note que si on écrit dedans. Fenêtre à ouvrir avec `--app=https://keep.google.com/`.

## Keep rapide 1.1.0 · Note vide · 15 novembre 2026

- Plus de phrase grise dans la note (« Créer une note… ») : elle reste vide jusqu'à ce qu'on écrive.

## Keep rapide 1.0.0 · Note rapide · 15 novembre 2026

Nouveau style `keep-rapide.user.css`, seulement pour Google Keep ouvert en fenêtre appli (`--app=https://keep.new`) :
- plus que la note ouverte, qui remplit la fenêtre ;
- cachés : barre du haut, menu, « Créer une note », les autres notes, le titre de la note, l'épingle, « Modification : … », et en bas mise en forme, collaborateur, archiver, annuler et rétablir ;
- les onglets ne changent pas (`@media (display-mode: standalone)`).

## Claude rapide 1.3.0 · Sans bandeau · 14 novembre 2026

- Plus de bandeau au-dessus de la zone de texte, comme « Vous avez utilisé 83 % de votre limite hebdomadaire · Obtenir plus d'utilisation ».

## Claude rapide 1.2.2 · Chargement propre · 13 novembre 2026

- Pendant les 3-4 s où claude.ai se charge, on ne voit plus la fausse barre latérale avec « Claude », la salutation ni la phrase grise : seulement la zone de texte, au milieu, avec la même bordure que la vraie. On peut déjà y écrire, claude.ai garde le texte.

## Claude rapide 1.1.0 · Zone de texte vide · 13 novembre 2026

- Plus de phrase grise dans la zone de texte (« Comment puis-je vous aider aujourd'hui ? », « Répondre… ») : la zone reste vide jusqu'à ce qu'on écrive.

## Claude rapide 1.0.0 · Question rapide · 13 novembre 2026

Nouveau style `claude-rapide.user.css`, seulement pour claude.ai ouvert en fenêtre appli (`--app=https://claude.ai/new`) :
- plus que la zone de texte, centrée sur la page d'accueil, et le choix du modèle à droite ;
- cachés : barre latérale, barre du haut (incognito, titre, Partager), salutation, artéfacts récents, « Projet », « Auto », trombone, micro, mode vocal, « Claude est une IA et peut commettre des erreurs » ;
- pas d'étoile devant les titres, rien ne penche au survol, même si Stylus magique est allumé sur claude.ai ;
- les onglets ne changent pas (`@media (display-mode: standalone)`).

## 1.2.4 et Stylus étude 1.1.2 · Curseur en bloc · 14 novembre 2026

Changé :
- Le curseur de texte des champs est un bloc rouge fixe (au lieu d'une barre fine), sur tous les sites.

## 1.2.3 et Stylus étude 1.1.1 · Curseur · 13 novembre 2026

Corrigé :
- Le curseur de texte était violet et fin sur les sites qui imposent leur propre couleur (champs de messagerie, éditeurs). Il est rouge et fixe dans tous les champs, sur tous les sites.

## Stylus étude 1.1.0 · Repos des yeux · 12 novembre 2026

Nouveau :
- Formules de Wikipédia et graphiques de Desmos et GeoGebra au gris du texte (ils étaient blanc pur) ; pareil pour les pages que le thème inverse (sites sans mode sombre, mails HTML de Gmail).
- YouTube : miniatures en gris, la couleur revient au survol de la vidéo.
- Les animations qui tournent en boucle sur les sites (bandeaux, cases grises qui clignotent, etc.) s'arrêtent après un tour ; les ronds de chargement continuent.
- Texte 10 % plus grand sur Wikipédia et les autres wikis, ArchWiki, la doc Python et Moodle.

## Stylus étude 1.0.1 · J'aime · 12 novembre 2026

Corrigé :
- YouTube : J'aime et Je n'aime pas formaient deux boutons séparés, le bord d'une seule moitié s'allumait au survol. Ils redeviennent une seule pastille grise avec un trait fin au milieu, dont tout le bord s'éclaircit au survol.

## Stylus étude 1.0.0 · Premier jet · 12 novembre 2026

Nouveau thème `stylus-etude.user.css`, fabriqué à partir de Stylus magique par `tools/etude.py` :
- couleurs « Encre » : texte gris clair, traits gris, liens lavande, violet seulement sur le bouton principal, icônes grises comme le texte ;
- plus de relief, de bascule ni d'étoiles ; au survol, seul le bord s'éclaircit ; polices des sites ;
- rouge seulement pour le curseur de texte, les erreurs et le danger ;
- images à 70 %, normales au survol ; compteurs en pastilles grises discrètes ;
- YouTube : plus de vidéos proposées ni de Shorts, la playlist et le chat restent ;
- interligne 1,7 sur Wikipédia, ArchWiki et la doc Python ; Stack Exchange : 80 caractères par ligne et interligne 1,7.

## Lecteur PDF · Languettes · 11 novembre 2026

Changé (`pdfjs/magique-pdfjs.css`, arrive tout seul par le timer) :
- La barre du haut est coupée en deux languettes accrochées au bord : à gauche le volet, la recherche, les pages et le zoom ; à droite les outils, télécharger, imprimer et ». Le milieu reste libre pour la barre d'Helium.
- Chaque languette dépasse de quelques pixels et descend seulement quand la souris arrive dans les 40 px du haut de son côté (avant : dès les 88 px du haut, sur toute la largeur).
- Tout à la même hauteur : boutons de 32 px, numéro de page et zoom en petites pastilles.
- « Zoom automatique » s'affiche « Auto » (la liste garde les noms complets).
- Télécharger passe à gauche de l'imprimante.

## 1.2.2 · Démarrage · 9 novembre 2026

Corrigé :
- WhatsApp : l'écran de démarrage était blanc (il s'affiche avant que le thème sombre soit chargé). Il est noir, avec une ✦ qui scintille à la place du logo et une barre violette.

## 1.2.1 · Compteur · 9 novembre 2026

Corrigé :
- WhatsApp : le nombre de messages non lus était blanc sur l'étiquette claire, donc invisible ; il est maintenant foncé.

## 1.2.0 · Salons · 9 novembre 2026

Nouveau :
- Instagram : 3 ✦ violet clair à la place des 3 points « en train d'écrire », elles gardent leur rebond.

Changé :
- Discord : plus de # devant les salons textuels ; dans les salons vocaux, le haut-parleur passe juste après le nom.

## 1.1.0 · Les étoiles · 9 novembre 2026

Nouveau :
- Les étoiles du portfolio : ✦ devant les gros titres, dans les étiquettes, dans un carré violet devant la rubrique en cours.
- Grande étoile à 8 branches au coin des boutons principaux et des cartes, environ un survol sur trois.
- ✦ qui scintille à la place des roues de chargement et des écrans de démarrage (Gmail, WhatsApp, Discord, Google Messages).
- 3 ✦ à la place des 3 points « en train d'écrire » (Discord, Google Messages, WhatsApp).

Changé :
- Gmail : mails non lus en gras avec une fine barre violette à gauche, sans cadre.
- WhatsApp : chiffre du compteur de non lus lisible, avec une ✦ dans l'étiquette.
- Carré de la rubrique en cours : carré violet, bord fin, vraie ✦ aqua au centre.
- Titres dont le texte est en bloc : l'étoile suit l'alignement du texte (titres centrés).

Corrigé :
- Instagram : nom du compte en haut des messages coupé, étoile au-dessus au lieu d'à gauche.
- YouTube : l'ombre des boutons J'aime / Partager mordait sur la description.
- Pas d'étoile sur les titres invisibles, les icônes, les logos, la recherche, les bandeaux du haut, ni les petits titres (Discord, LinkedIn, Agenda, Traduction, Amazon…).

À part, le lecteur PDF (`pdfjs/magique-pdfjs.css`, mis à jour par son timer) : fond violet et bord rouge comme Xournal, barre du haut en capsule, mot trouvé visible sous la barre de recherche.

## 1.0.0 · Premier style · 8 novembre 2026

- Noir OLED, violet et bleu, titres en Gloock : le style du Nouvel onglet sur plus de 250 sites.
- Passes site par site : Gmail, YouTube, Discord, Moodle, ADE, claude.ai, Gemini, Keep, DuckDuckGo, Wikipédia, GitHub, SoundCloud, anime-sama, chess.com, messageries.
- Volet violet entre deux pages d'un même site, dans un style à part (`volet.user.css`).
