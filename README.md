# TP — Maîtriser les registres Docker : Docker Hub et GHCR

Application HTTP Node.js sans dépendance, Dockerfile, script Python optionnel de publication et tests. Le port du conteneur est 80. Les endpoints / et /health renvoient la version de l'image.

## Prérequis
Docker Desktop démarré, compte Docker Hub et GitHub. Node.js et Python 3 sont facultatifs pour les vérifications locales/scripts. Extraire le ZIP et ouvrir un terminal dans son dossier.

## 1 — Construire et tester la version 1.0

```bash
docker build --build-arg APP_VERSION=1.0 -t mon-app:1.0 .
docker run --rm -d --name mon-app-test -p 8080:80 mon-app:1.0
curl http://localhost:8080/
curl http://localhost:8080/health
docker stop mon-app-test
```

Sous PowerShell, utiliser curl.exe. La réponse JSON contient version: "1.0".

## 2 — Publier sur Docker Hub
Sur hub.docker.com, créer le repository mon-app-devops (public pour ce TP ou privé si nécessaire). Créer un token d'accès avec permission d'écriture. Remplacer MON_OWNER par votre vrai nom Docker Hub EN MINUSCULES dans toutes les commandes. Le token doit être saisi uniquement dans le prompt de docker login, jamais dans une commande ni dans le code.

```bash
docker login -u MON_OWNER
docker tag mon-app:1.0 MON_OWNER/mon-app-devops:1.0
docker push MON_OWNER/mon-app-devops:1.0
docker pull MON_OWNER/mon-app-devops:1.0
```

Vérifier le tag 1.0 dans le repository Docker Hub. 

## 3 — Version 1.1 et latest
Construire une version distincte, avec APP_VERSION=1.1. Tester avant de promouvoir latest.

```bash
docker build --build-arg APP_VERSION=1.1 -t mon-app:1.1 .
docker run --rm -d --name mon-app-test -p 8080:80 mon-app:1.1
curl http://localhost:8080/health
docker stop mon-app-test
docker tag mon-app:1.1 MON_OWNER/mon-app-devops:1.1
docker push MON_OWNER/mon-app-devops:1.1
docker tag mon-app:1.1 MON_OWNER/mon-app-devops:latest
docker push MON_OWNER/mon-app-devops:latest
docker images
```

latest est un alias mobile : pour le déploiement, privilégier un tag versionné ou un digest. Pour revenir à 1.0, lancer l'image avec :1.0.

## 4 — Vérifier la suppression et le pull

```bash
docker rmi MON_OWNER/mon-app-devops:1.0
docker pull MON_OWNER/mon-app-devops:1.0
docker run --rm -d --name test-pull -p 8080:80 MON_OWNER/mon-app-devops:1.0
curl http://localhost:8080
docker stop test-pull
```

Les couches partagées peuvent rester en cache. Un test depuis une autre machine est plus probant.

## 5 — Publier sur GitHub Container Registry (GHCR)
Dans GitHub, créer un personal access token (classic) avec read:packages et write:packages, durée limitée. Pour un namespace d'organisation, vérifier les autorisations et les éventuelles exigences SSO. Remplacer GH_OWNER par le namespace du package en minuscules et GH_LOGIN par votre identifiant de connexion GitHub.

```bash
docker login ghcr.io -u GH_LOGIN
docker tag mon-app:1.0 ghcr.io/GH_OWNER/mon-app-devops:1.0
docker push ghcr.io/GH_OWNER/mon-app-devops:1.0
docker tag mon-app:1.1 ghcr.io/GH_OWNER/mon-app-devops:1.1
docker push ghcr.io/GH_OWNER/mon-app-devops:1.1
docker tag mon-app:1.1 ghcr.io/GH_OWNER/mon-app-devops:latest
docker push ghcr.io/GH_OWNER/mon-app-devops:latest
docker pull ghcr.io/GH_OWNER/mon-app-devops:1.1
docker images
```

Vérifier les tags dans Packages sur le profil GitHub ou l'organisation. L'image peut être privée ; modifier la visibilité uniquement si vous souhaitez la rendre publique. Un push de package ne crée pas automatiquement un dépôt Git de code. Lier éventuellement le package au dépôt depuis sa page de paramètres.

## 6 — Script facultatif et contrôle des références
Le script prépare les commandes sans contacter de registre par défaut. Remplacer demo-user par votre vrai namespace.

```bash
python scripts/publish.py --registry hub --owner demo-user --version 1.0
python scripts/publish.py --registry hub --owner demo-user --version 1.1 --latest
python scripts/publish.py --registry ghcr --owner demo-user --version 1.1 --latest
python -m unittest discover -s tests -v
```

Après avoir effectué le docker login, testé la version et vérifié les commandes proposées, ajouter --execute pour construire, taguer, pousser et tirer réellement l'image. Ne pas utiliser --execute avec le namespace d'exemple. Pour promouvoir latest, fournir explicitement --latest.

## 7 — Sécurité
- Ne jamais ajouter les tokens, mots de passe, fichiers .env ou clés à l'image et ne pas afficher le fichier Docker config.json : il peut contenir des identifiants.
- Utiliser le gestionnaire d'identifiants Docker ou les secrets de CI/CD, avec permissions minimales.
- ARG APP_VERSION n'est pas un secret.
- Nettoyer la session : docker logout puis docker logout ghcr.io.

## Vérification de cette archive
Les réponses HTTP des versions 1.0 et 1.1 ont été testées avec Node.js directement. Les tests de génération des références et plans de publication sont locaux. Docker n'est pas disponible dans l'environnement de préparation : les pushes/pulls, l'authentification et l'exécution des conteneurs ne sont pas vérifiés ici. Aucune publication externe n'a été effectuée.
