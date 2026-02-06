# Ski Rental Management System

Application complète de gestion de location de ski avec prédiction de taille de matériel.

## Architecture

- **Backend** : FastAPI, SQLAlchemy, PostgreSQL, Alembic (supporté, init via `create_all` pour MVP), Pandas
- **Frontend** : React, Vite, MUI, React Query
- **Deployment** : Docker Compose

## Prérequis

- Docker & Docker Compose installés.

## Démarrage rapide (Local avec Docker)

1. **Lancer la stack complète :**
   ```bash
   docker-compose up --build
   ```

2. **Accéder à l'application :**
   - Frontend : [http://localhost:3000](http://localhost:3000)
   - API Docs : [http://localhost:8000/docs](http://localhost:8000/docs)

3. **Comptes de test (créés au démarrage) :**
   - **Admin** : `admin@rental.com` / `admin`
   - **Client** : `client@valtho.com` / `client`

## Fonctionnalités

1. **Login** : Accès sécurisé JWT.
2. **Dashboard** : Vue des commandes (Client/Admin).
3. **Gestion Commande** :
   - Import CSV/Excel ou Lien Google Sheet.
   - Édition manuelle des étudiants.
4. **Algorithme** :
   - Cliquez sur "Générer Recommandations".
   - Le système propose : taille chaussures, skis, bâtons, casque.
   - Vous pouvez corriger via la colonne "Actual" (feedback loop).

## Structure du projet

```
.
├── backend/            # API Python FastAPI
│   ├── app/
│   │   ├── algo.py     # Logique métier estimation taille
│   │   ├── models.py   # Modèles DB SQLAlchemy
│   │   └── ...
├── frontend/           # React + Vite + MUI
├── samples/            # Fichiers d'exemple pour import
└── docker-compose.yml
```

## Import Exemple

Un fichier d'exemple se trouve dans `samples/students_import.csv`.
Vous pouvez le convertir en Excel (.xlsx) pour tester l'upload Excel.

colonnes attendues (headers insensibles à la casse) :
- `first_name`, `last_name`
- `height` (cm), `weight` (kg)
- `shoe` (EU ou Mondo)
- `level` (BEGINNER, INTERMEDIATE, ADVANCED)
- `discipline` (SKI, SNOWBOARD)

## Pistes d'amélioration (Roadmap)

1. **Algo V1** : Utiliser les données accumulées (`GearActual`) pour entraîner un modèle de régression simple (scikit-learn) au lieu des règles statiques v0.
2. **Multi-tenant** : Isolation plus stricte des données clients.
3. **Scan** : Ajout de scan Code-barres/QR code pour le matériel lors de l'attribution.
