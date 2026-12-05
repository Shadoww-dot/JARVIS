# J.A.R.V.I.S.

Assistant personnel modulaire — prototype initial.

## Objectif

Construire progressivement un assistant personnel en français, utilisable sur Windows et accessible depuis iPhone via une future interface sécurisée.

## État du prototype

- Conversation textuelle locale : disponible
- Mémoire locale SQLite : disponible
- Interface web locale : disponible
- **Voix (v0.2)** : module TTS local (pyttsx3) et STT local (Vosk) — *optionnel, à activer manuellement*
- Recherche web, contrôle PC, gaming et maison connectée : modules à intégrer
- Accès distant iPhone : à mettre en place avec authentification et HTTPS

## Installation (Windows)

Python 3.11 ou supérieur recommandé.

```powershell
py -m venv .venv
.\\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Ouvre ensuite l'adresse locale affichée par Streamlit.

### Dépendances vocales optionnelles (v0.2)

Pour activer les fonctionnalités vocales (TTS + STT), installez les dépendances optionnelles :

```powershell
pip install pyttsx3 vosk
```

- **pyttsx3** — synthèse vocale locale (hors ligne).
- **vosk** — reconnaissance vocale locale (hors ligne).

## Configuration du modèle Vosk (STT)

Téléchargez le modèle vocal français depuis la [page officielle des modèles Vosk](https://alphacephei.com/vosk/models).

1. Décompressez le modèle (ex. `vosk-model-small-fr-0.4`) dans un dossier local.
2. Placez-le dans `models/vosk-model-fr` (ou un autre chemin personnalisé).
3. Définissez la variable d'environnement `JARVIS_VOSK_MODEL_PATH` pour pointer vers ce dossier.

> Le prototype fonctionne sans aucun modèle vocal — les fonctionnalités vocales restent désactivées par défaut.

## Configuration

Copier `.env.example` vers `.env` et compléter uniquement les clés nécessaires aux futurs fournisseurs de modèles. Le prototype fonctionne sans clé externe.

Variables d'environnement disponibles :

| Variable | Valeur par défaut | Description |
|---|---|---|
| `JARVIS_DB_PATH` | `jarvis_memory.sqlite3` | Chemin de la base de données SQLite |
| `JARVIS_ENABLE_SYSTEM_ACTIONS` | `false` | Autoriser les actions système |
| `JARVIS_ENABLE_VOICE` | `false` | Activer les fonctionnalités vocales |
| `JARVIS_VOSK_MODEL_PATH` | `models/vosk-model-fr` | Chemin vers le modèle Vosk français |

## Sécurité et vie privée

- Les actions système sont désactivées par défaut.
- Les fonctionnalités vocales sont **désactivées par défaut** et nécessitent une action explicite de l'utilisateur (case à cocher dans l'interface).
- La synthèse vocale et la reconnaissance vocale s'exécutent **localement** : aucune donnée audio n'est envoyée à des services externes.
- Aucune clé API ni secret n'est stocké dans le dépôt.
- **Aucun accès au microphone** ni aucune synthèse vocale ne se produit sans l'intervention explicite de l'utilisateur.
- Le microphone n'est utilisé qu'en mode "une seule prise" (un-shot) lorsque l'utilisateur active la case à cocher "Activer les fonctionnalités vocales".

## Structure

- `jarvis/` : logique applicative
  - `voice.py` : module vocal TTS/STT hors ligne
- `app.py` : interface Streamlit
- `tests/` : tests unitaires
- `config/` : configuration

## Tests

```powershell
pytest
```

Les tests pour le module vocal utilisent des dépendances simulées (mocks) et s'exécutent sans microphone, matériel audio, téléchargement de modèles ou installation de pyttsx3/vosk.

## Dépannage

| Problème | Solution |
|---|---|
| `ImportError: pyttsx3 is not installed` | Installez `pyttsx3` avec `pip install pyttsx3` |
| `ImportError: vosk is not installed` | Installez `vosk` avec `pip install vosk` |
| `RuntimeError: Vosk model directory not found` | Téléchargez un modèle français depuis [alphacephei.com/vosk/models](https://alphacephei.com/vosk/models) et placez-le dans le dossier spécifié |
| `st.audio_input` indisponible | Mettez à jour Streamlit vers la version 1.40+ avec `pip install -U streamlit` |
| Synthèse vocale ne fonctionne pas sur Windows | Assurez-vous que des voix françaises sont installées dans les paramètres Windows (Panneau de configuration > Reconnaissance vocale > Paroles) |

## Licence

À définir.
