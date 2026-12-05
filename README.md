# J.A.R.V.I.S.
Assistant personnel modulaire — prototype initial.

## Objectif
Construire progressivement un assistant personnel en français, utilisable sur Windows et accessible depuis iPhone via une future interface sécurisée.

## État du prototype
- Conversation textuelle locale : disponible
- Mémoire locale SQLite : disponible
- Interface web locale : disponible
- Commandes vocales : prochaine étape
- Synthèse vocale féminine : prochaine étape
- Recherche web, contrôle PC, gaming et maison connectée : modules à intégrer
- Accès distant iPhone : à mettre en place avec authentification et HTTPS

## Installation (Windows)
Python 3.11 ou supérieur recommandé.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Ouvre ensuite l'adresse locale affichée par Streamlit.

## Configuration
Copier `.env.example` vers `.env` et compléter uniquement les clés nécessaires aux futurs fournisseurs de modèles. Le prototype fonctionne sans clé externe.

## Sécurité
Les actions système sont désactivées par défaut. Toute action ayant un effet externe devra passer par une politique d'autorisation explicite. Ne stocke jamais de mot de passe ou de jeton dans le dépôt.

## Structure
- `jarvis/` : logique applicative
- `app.py` : interface Streamlit
- `tests/` : tests unitaires
- `config/` : configuration

## Licence
À définir.
