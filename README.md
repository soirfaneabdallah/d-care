# D-CARE — Carnet médical numérique

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688.svg)
![Flutter](https://img.shields.io/badge/Flutter-frontend-02569B.svg)
![Statut](https://img.shields.io/badge/statut-prototype-orange.svg)

**D-CARE** est une plateforme de santé numérique qui relie patients, médecins et établissements de soins autour d'un carnet médical partagé, sécurisé et placé sous le contrôle du patient.

Elle ajoute à ce carnet une couche d'intelligence artificielle **d'aide à la décision** : résumés de dossier par LLM, analyses d'imagerie et de données (paludisme, diabète) et suivi des personnes âgées. Les patients qui le souhaitent peuvent aussi partager leurs données, de façon pseudonymisée, pour la recherche scientifique et académique.

> **Avertissement.** D-CARE est un prototype de recherche. Ses modèles d'IA n'ont pas fait l'objet d'une validation clinique : ils fournissent une aide à la lecture et ne remplacent jamais l'avis d'un professionnel de santé. Ne pas utiliser avec de vraies données de santé sans les validations décrites en [Avant un usage réel](#avant-un-usage-réel).

---

## Sommaire

- [Fonctionnalités](#fonctionnalités)
- [État du projet](#état-du-projet)
- [Architecture](#architecture)
- [Structure du dépôt](#structure-du-dépôt)
- [Sécurité et confidentialité](#sécurité-et-confidentialité)
- [Démarrage rapide](#démarrage-rapide)
- [Tests](#tests)
- [API](#api)
- [Intelligence artificielle](#intelligence-artificielle)
- [Feuille de route](#feuille-de-route)
- [Avant un usage réel](#avant-un-usage-réel)
- [Licence](#licence)

---

## Fonctionnalités

| Domaine | Ce que D-CARE apporte |
|---|---|
| **Carnet médical** | Consultations, ordonnances, résultats d'analyses, constantes et documents réunis dans un dossier unique |
| **Contrôle par le patient** | Le patient choisit quels médecins accèdent à son dossier et peut retirer cet accès à tout moment |
| **Communication** | Rendez-vous, messagerie sécurisée médecin-patient, rappels de traitement |
| **Résumés par LLM** | Synthèse de l'historique pour le médecin, avec citation de chaque source et avertissement explicite |
| **Aide au diagnostic** | Paludisme (frottis sanguins), diabète (score de risque), extensible à d'autres modèles |
| **Personnes âgées** | Suivi des constantes dans le temps, détection d'anomalies, alertes graduées |
| **Services hospitaliers** | Orientation, référencement entre structures, tableau de bord de santé publique |
| **Recherche** | Partage de données volontaire, granulaire et révocable, avec journal de consentement |

---

## État du projet

| Brique | État |
|---|---|
| `backend` : authentification, rôles, audit, consentements, liens de soin, documents privés | **Phase 1 réalisée** |
| `backend` : passerelle LLM (anonymisation, citations vérifiées) et registre de modèles | **Réalisés** (logique pure testée) |
| `backend` : domaine médical (consultations, ordonnances, analyses, rendez-vous, messagerie) | À faire |
| `ai-service` : service d'inférence et modèles (paludisme, diabète, personnes âgées) | À faire |
| `frontend` : application Flutter (patient, médecin, administrateur) | En cours : socle réseau et thème écrits, écrans à faire |
| `infra` : Docker Compose, intégration continue | À faire |

**Niveau de vérification du backend :** les 45 tests unitaires de la logique pure s'exécutent et passent. Les 15 tests d'intégration de l'API sont écrits mais n'ont pas encore été exécutés : lancer `pytest` est la première étape de validation (voir [Tests](#tests)).

---

## Architecture

```mermaid
flowchart LR
    A["Application Flutter<br/>patient · médecin · admin"] -->|HTTPS + JWT| B["Backend FastAPI<br/>API métier, rôles, audit"]
    B --> C[("PostgreSQL")]
    B --> D[("Stockage privé<br/>des documents")]
    B -->|réseau interne<br/>jeton de service| E["ai-service<br/>passerelle LLM + modèles"]
    E -->|identifiants masqués| F["API LLM externe"]
```

Principes directeurs :

- L'application ne parle **qu'au backend**. Le `ai-service` n'est jamais exposé publiquement.
- Le backend construit des entrées minimales pour l'IA, enregistre le résultat et l'audite.
- Tout appel à un LLM externe passe par **une seule passerelle** qui masque les identifiants directs.
- Chaque modèle de diagnostic est un **plugin** décrit par une fiche (usage prévu, limites, niveau de validation) : en ajouter un ne demande aucune refonte.

---

## Structure du dépôt

```text
D-CARE/
├── backend/
│   ├── app/
│   │   ├── core/          # configuration stricte, base de données, jetons, mots de passe
│   │   ├── domain/        # règles pures : permissions, consentement, mots de passe, fichiers
│   │   ├── models/        # tables SQLAlchemy
│   │   ├── services/      # logique métier (auth, audit, consentement, soins, fichiers)
│   │   │   └── llm/       # passerelle LLM : anonymisation, citations, fournisseur interchangeable
│   │   ├── ml/            # registre extensible des modèles de diagnostic
│   │   ├── api/           # dépendances FastAPI et routes /api/v1
│   │   └── main.py
│   ├── migrations/        # Alembic
│   └── tests/
│       ├── unit/          # logique pure
│       └── integration/   # API complète via TestClient
├── ai-service/            # (à venir) inférence et passerelle LLM
├── frontend/              # (en cours) application Flutter
├── infra/                 # (à venir) Docker Compose
├── docs/
│   └── ARCHITECTURE.md    # décisions de conception et limites
└── README.md
```

---

## Sécurité et confidentialité

La sécurité est une exigence de conception, pas une option ajoutée après coup.

**Authentification**
- Mots de passe hachés avec **Argon2id** ; politique : 10 caractères minimum, une lettre et un chiffre, ni e-mail ni nom.
- Jeton d'accès de 15 minutes ; jeton de rafraîchissement de 7 jours à **rotation et usage unique**. Présenter un jeton déjà consommé révoque toutes les sessions du compte (vol présumé).
- Le type de jeton est toujours vérifié : un jeton de rafraîchissement n'ouvre jamais l'API.
- Verrouillage du compte après 5 échecs ; réponse identique pour un compte inconnu, verrouillé ou inactif (pas d'énumération).
- L'inscription ne crée que des **patients**. Médecins et administrateurs sont créés par un administrateur, avec un mot de passe initial à changer.

**Autorisations (principe du moindre privilège)**

| Rôle | Peut | Ne peut pas |
|---|---|---|
| Patient | voir et alimenter son dossier, gérer ses consentements, choisir qui y accède | voir un autre patient |
| Médecin | consulter le dossier des patients qui lui ont ouvert l'accès | accéder sans lien actif |
| Administrateur | créer et désactiver des comptes du personnel | **lire une donnée médicale** |

**Données et documents**
- Documents stockés hors du dossier web, sous un nom aléatoire, avec contrôle du **type réel par signature** (PDF, PNG, JPEG), taille bornée et empreinte SHA-256.
- Lecture uniquement par un endpoint authentifié et **journalisé** ; un document non autorisé renvoie la même erreur 404 qu'un document inexistant.
- Aucun dossier public d'envois.

**Audit** : connexions, refus d'accès, lecture et dépôt de documents, consentements, liens de soin et résumés IA sont tracés (acteur, rôle, action, patient concerné, résultat), **sans jamais enregistrer de contenu médical**.

**LLM externe** : identifiants directs masqués avant l'envoi, citations `[#id]` imposées puis vérifiées, interdiction de poser un diagnostic, contenu du dossier traité comme donnée (défense contre l'injection de prompt), seules des métadonnées dans l'audit.

**Configuration** : l'application **refuse de démarrer** sans `SECRET_KEY` robuste, et refuse en production SQLite, CORS ouvert, mode debug ou création automatique des tables.

Détails, limites et travaux restants : [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## Démarrage rapide

**Prérequis :** Python 3.11 ou supérieur.

```bash
cd backend
python -m venv .venv
source .venv/bin/activate              # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt

cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(64))"
# coller le résultat dans SECRET_KEY du fichier .env

uvicorn app.main:app --reload
```

Documentation interactive : <http://localhost:8000/docs> (désactivée en production).

### Configuration

| Variable | Rôle | Défaut |
|---|---|---|
| `SECRET_KEY` | Clé de signature des jetons (**obligatoire**, 32 caractères aléatoires minimum) | — |
| `APP_ENV` | `development`, `staging` ou `production` | `development` |
| `DATABASE_URL` | Base de données (PostgreSQL en production) | SQLite local |
| `ALLOWED_ORIGINS` | Origines CORS autorisées, séparées par des virgules (`*` refusé) | vide |
| `PRIVATE_STORAGE_DIR` | Dossier privé des documents | `./private_storage` |
| `MAX_UPLOAD_MB` | Taille maximale d'un document | `10` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Durée du jeton d'accès | `15` |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Durée du jeton de rafraîchissement | `7` |
| `MAX_FAILED_LOGINS` / `LOCKOUT_MINUTES` | Verrouillage après échecs | `5` / `15` |
| `AUTO_CREATE_TABLES` | Création automatique des tables (**développement uniquement**) | `false` |

### Base de données

En développement, `AUTO_CREATE_TABLES=true` crée les tables au démarrage. Partout ailleurs, utiliser Alembic :

```bash
alembic revision --autogenerate -m "initial"
alembic upgrade head
```

### Premier administrateur

Aucune inscription ne peut produire un administrateur : le premier compte se crée hors de l'API.

```bash
python - <<'PY'
from app.core.database import SessionLocal
from app.core.passwords import hash_password
from app.models.user import User

with SessionLocal() as db:
    db.add(User(
        email="admin@exemple.org",
        password_hash=hash_password("Mot-de-passe-solide-2026"),
        first_name="Admin", last_name="D-CARE",
        role="admin", must_change_password=True,
    ))
    db.commit()
PY
```

---

## Tests

```bash
cd backend

# Logique pure : permissions, consentement, jetons, anonymisation, registre de modèles
python -m unittest discover -s tests/unit -t .

# Unitaires + intégration de l'API (nécessite requirements-dev.txt)
pytest
```

Les tests d'intégration vérifient notamment : l'inscription refuse tout rôle choisi par le client, un jeton de rafraîchissement n'ouvre pas l'API, la réutilisation d'un jeton révoque la session, l'administrateur ne lit aucun document médical, un médecin sans lien de soin reçoit une erreur 404, et un exécutable déguisé en PDF est refusé.

---

## API

Préfixe `/api/v1`. Contrôle de santé : `GET /health`.

| Zone | Routes | Rôle |
|---|---|---|
| Authentification | `POST /auth/register`, `/auth/login`, `/auth/refresh`, `/auth/logout`, `/auth/change-password` ; `GET /auth/me` | tous |
| Administration | `POST /admin/users`, `GET /admin/users`, `PATCH /admin/users/{id}/active` | administrateur |
| Consentements | `GET /consents/me`, `PUT /consents` | patient |
| Soins | `GET /care/doctors`, `GET` et `POST /care/links`, `DELETE /care/links/{doctor_id}` | patient |
| Soins | `GET /care/patients` | médecin |
| Documents | `POST /files`, `GET /files`, `GET /files/{id}` | patient, médecin lié |

La connexion (`/auth/login`) attend un formulaire OAuth2 standard (`username`, `password`). Le schéma complet est disponible sur `/docs` en développement.

---

## Intelligence artificielle

### Résumés par LLM

Le LLM est appelé via une **API distante** : aucun matériel local n'est requis. Le fournisseur est interchangeable (il suffit d'implémenter le contrat `LLMProvider`). La passerelle :

1. masque les identifiants directs avant l'envoi ;
2. impose la citation de chaque affirmation avec `[#id]` et vérifie ces citations dans la réponse ;
3. interdit au modèle de poser un diagnostic ou de recommander un traitement ;
4. ne conserve dans l'audit que des métadonnées.

Le masquage est **heuristique** : il ne garantit pas l'anonymat d'un texte libre. Il complète, sans les remplacer, un contrat avec le fournisseur (pas d'entraînement sur les données, conservation minimale) et la minimisation des données envoyées.

### Modèles de diagnostic

Un modèle est décrit par une fiche `ModelCard` (tâche, type d'entrée, usage prévu, limites, niveau de validation, métriques) et une méthode `predict`. Chaque prédiction porte le **nom et la version** du modèle. Tant qu'un modèle n'est pas `clinically_validated`, une relecture par un médecin est obligatoire.

| Modèle | Entrée | Statut |
|---|---|---|
| Paludisme | image de frottis sanguin | prévu |
| Diabète | variables cliniques simples (score de risque) | prévu |
| Suivi des personnes âgées | séries temporelles de constantes | prévu |

---

## Feuille de route

| Phase | Contenu | État |
|---|---|---|
| 1 | Authentification, rôles, audit, consentement, liens de soin, documents, passerelle LLM, registre de modèles | **Faite** |
| 2 | Domaine médical : consultations, ordonnances, analyses, rendez-vous, messagerie | À faire |
| 3 | Application Flutter : patient, médecin, administrateur | En cours |
| 4 | Service IA : résumé LLM branché, modèle paludisme | À faire |
| 5 | Zone de recherche pseudonymisée, tableau de santé publique, mode hors ligne, démonstration | À faire |

Travaux transverses restants : réinitialisation de mot de passe, double authentification du personnel, limitation de débit, chiffrement au repos, sauvegardes, Docker Compose, intégration continue.

---

## Avant un usage réel

Ne traiter aucune vraie donnée de santé avant d'avoir réuni :

- l'accord d'un comité d'éthique ou de l'établissement partenaire ;
- une analyse d'impact sur la protection des données ;
- des contrats avec l'hébergeur et le fournisseur de LLM (pas d'entraînement sur les données, conservation minimale, lieu d'hébergement connu) ;
- le chiffrement au repos, des sauvegardes testées et une revue de sécurité indépendante ;
- le recueil d'un consentement éclairé des patients ;
- la clarification du statut de dispositif médical logiciel dans le pays de déploiement.

---

## Licence

À définir par les auteurs du projet.