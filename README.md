# Portail ONIG — Observatoire National de l'Industrie de la Guinée

Portail Streamlit : pages publiques, authentification par compte, espace de travail par profil
(contributeur, gestionnaire, administrateur, décideur), journal des opérations.

## Lancer en local

```bash
cd portail
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Au premier démarrage, le portail affiche **Première installation** : créez le compte administrateur
(mot de passe de 10 caractères minimum, lettres et chiffres). Il peut ensuite créer les autres comptes
(page *Gestion des utilisateurs*). Chaque utilisateur change son mot de passe temporaire à la première connexion.

Pour une démonstration avec les cinq comptes d'exemple, lancer avec un mot de passe commun :

```bash
DEMO_PASSWORD=Demo2026Obs streamlit run app.py
```

Comptes : `admin1`, `gestionnaire1`, `contrib_conakry`, `contrib_kankan`, `decideur1`.

## Sécurité

- Mots de passe hachés PBKDF2-SHA256 (240 000 itérations, sel aléatoire par compte) ; jamais stockés en clair.
- Verrouillage de 10 minutes après 5 échecs ; connexions, échecs et blocages sont journalisés.
- Déconnexion automatique après 30 minutes d'inactivité.
- Droits par profil vérifiés côté serveur dans `workflow.py`, refus journalisés.
- Aucun secret dans le code : variables d'environnement ou `st.secrets` (voir `.env.example`).
- Servir le portail en HTTPS (assuré par les hébergeurs ci-dessous).

## Mise en ligne

La base SQLite (`observatoire_workflow.db`) contient les comptes et le journal : elle doit être **persistante**.

**Option A — Render / Railway / Fly.io (recommandé, persistant).** Déployer le dossier avec le `Dockerfile`,
monter un disque persistant sur `/data`, définir `ADMIN_LOGIN`, `ADMIN_PASSWORD` (et jamais `DEMO_PASSWORD`
en production). Le HTTPS est fourni.

**Option B — Streamlit Community Cloud (gratuit, démonstration).** Pousser le dossier sur GitHub, créer l'application
sur share.streamlit.io (fichier `app.py`), coller les secrets de `.streamlit/secrets.toml.example`.
Attention : le disque est **éphémère**, les comptes créés et les soumissions sont perdus à chaque redémarrage ;
`ADMIN_*` (et `DEMO_PASSWORD`) recréent les comptes de base. Adapté à une démo de soutenance, pas à la production.

**Option C — Hugging Face Spaces (Docker).** Créer un Space de type Docker, y pousser ce dossier, définir les secrets.

## Structure

| Fichier | Rôle |
|---|---|
| `app.py` | Point d'entrée, authentification, navigation par profil |
| `theme.py` | Charte graphique et composants |
| `content.py` | Pages publiques et pages d'information |
| `workflow_ui.py` | Pages de l'espace de travail et du compte |
| `workflow.py` | Logique métier, droits, authentification, journal |
| `core.py` | Configuration, connexion, données de référence |
