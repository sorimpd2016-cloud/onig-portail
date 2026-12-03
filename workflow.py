"""Flux de travail de l'observatoire : soumission, contrôle, validation,
gestion des droits, historique et publication.

Module sans dépendance à Streamlit (SQLite de la bibliothèque standard),
afin que la logique soit testable séparément de l'interface.

Important : l'identité de l'utilisateur est choisie dans l'interface à titre
de démonstration. Il n'y a pas d'authentification réelle (voir le mémoire,
section Limites et perspectives). En revanche, les droits associés à chaque
profil sont bien vérifiés ici, côté logique métier, et chaque opération
(réussie ou refusée) est consignée dans le journal.
"""
import hashlib
import hmac
import os
import re
import sqlite3
from datetime import datetime, timedelta

ROLES = ["contributeur", "gestionnaire", "administrateur", "decideur"]

# Droits par profil (le profil « public » n'a pas de compte : il ne voit que
# les données publiées, agrégées).
DROITS = {
    "contributeur": {"soumettre"},
    "gestionnaire": {"valider", "publier", "consulter_soumissions", "consulter_detail"},
    "administrateur": {"gerer_utilisateurs", "consulter_journal", "consulter_detail"},
    "decideur": {"consulter_detail"},
}

# Mesures saisies par le contributeur : (libellé, unité, borne max éventuelle)
MESURES = {
    "emploi_direct": ("Emploi direct", "personnes", None),
    "chiffre_affaires_milliards_gnf": ("Chiffre d'affaires", "milliards GNF", None),
    "valeur_ajoutee_milliards_gnf": ("Valeur ajoutée", "milliards GNF", None),
    "part_femmes_emploi_pct": ("Part des femmes dans l'emploi", "%", 100.0),
    "conformite_fiscale_pct": ("Conformité fiscale", "%", 100.0),
    "emissions_co2_tonnes": ("Émissions de CO2", "tonnes", None),
}

# Mesures qui doivent être strictement positives (un zéro signale en général une saisie vide).
MESURES_POSITIVES = {"emploi_direct", "chiffre_affaires_milliards_gnf", "valeur_ajoutee_milliards_gnf", "emissions_co2_tonnes"}

UTILISATEURS_DEMO = [
    ("contrib_conakry", "Contributeur Conakry", "contributeur", "Conakry"),
    ("contrib_kankan", "Contributeur Kankan", "contributeur", "Kankan"),
    ("gestionnaire1", "Gestionnaire (ministère pilote)", "gestionnaire", ""),
    ("admin1", "Administrateur technique", "administrateur", ""),
    ("decideur1", "Décideur", "decideur", ""),
]


def _now():
    return datetime.now().isoformat(sep=" ", timespec="seconds")


def connecter(chemin="observatoire_workflow.db"):
    con = sqlite3.connect(chemin, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.executescript(
        """
        CREATE TABLE IF NOT EXISTS utilisateurs(
            login TEXT PRIMARY KEY, nom TEXT, role TEXT, region TEXT,
            actif INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS soumissions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            annee INTEGER, region TEXT, secteur TEXT, version INTEGER,
            statut TEXT, auteur TEXT, date_soumission TEXT,
            alertes TEXT, decideur_login TEXT, date_decision TEXT, motif TEXT,
            date_publication TEXT);
        CREATE TABLE IF NOT EXISTS valeurs(
            soumission_id INTEGER, mesure TEXT, valeur REAL,
            PRIMARY KEY(soumission_id, mesure));
        CREATE TABLE IF NOT EXISTS journal(
            id INTEGER PRIMARY KEY AUTOINCREMENT, horodatage TEXT,
            utilisateur TEXT, role TEXT, action TEXT, objet TEXT, detail TEXT);
        """
    )
    _migrer(con)
    return con


def _migrer(con):
    """Ajoute les colonnes d'authentification aux bases créées avant leur introduction."""
    cols = {r["name"] for r in con.execute("PRAGMA table_info(utilisateurs)")}
    for nom, ddl in (("mdp_hash", "TEXT"), ("sel", "TEXT"), ("doit_changer", "INTEGER DEFAULT 0"),
                     ("derniere_connexion", "TEXT")):
        if nom not in cols:
            con.execute(f"ALTER TABLE utilisateurs ADD COLUMN {nom} {ddl}")
    con.commit()


# ---------------------------------------------------------------- journal
def journaliser(con, login, action, objet="", detail=""):
    u = con.execute("SELECT role FROM utilisateurs WHERE login=?", (login,)).fetchone()
    con.execute(
        "INSERT INTO journal(horodatage,utilisateur,role,action,objet,detail) VALUES(?,?,?,?,?,?)",
        (_now(), login, u["role"] if u else "?", action, objet, detail),
    )
    con.commit()


def lire_journal(con, login, limite=200):
    _exiger(con, login, "consulter_journal")
    return [dict(r) for r in con.execute(
        "SELECT horodatage,utilisateur,role,action,objet,detail FROM journal ORDER BY id DESC LIMIT ?",
        (limite,))]


# ---------------------------------------------------------------- droits
def utilisateur(con, login):
    return con.execute("SELECT * FROM utilisateurs WHERE login=?", (login,)).fetchone()


def autorise(con, login, droit):
    u = utilisateur(con, login)
    return bool(u and u["actif"] and droit in DROITS.get(u["role"], set()))


def _exiger(con, login, droit):
    if not autorise(con, login, droit):
        journaliser(con, login, "ACCES_REFUSE", droit, "droit insuffisant ou compte désactivé")
        raise PermissionError(f"Droit « {droit} » refusé pour {login}.")


# ---------------------------------------------------------------- contrôles
def controler(valeurs, secteur, reference=None):
    """Retourne (erreurs bloquantes, alertes à examiner).

    Erreurs : valeur manquante, non numérique, négative, pourcentage > 100.
    Alertes : valeur extrême selon la règle de Tukey (1,5 x IQR) dans le
    secteur (si un jeu de référence est fourni) et valeur ajoutée supérieure
    au chiffre d'affaires.
    """
    erreurs, alertes = [], []
    for m, (lib, _u, vmax) in MESURES.items():
        v = valeurs.get(m)
        if v is None or v == "":
            erreurs.append(f"{lib} : valeur manquante")
            continue
        try:
            x = float(v)
        except (TypeError, ValueError):
            erreurs.append(f"{lib} : valeur non numérique")
            continue
        if x < 0:
            erreurs.append(f"{lib} : valeur négative")
        elif x == 0 and m in MESURES_POSITIVES:
            erreurs.append(f"{lib} : valeur nulle (une valeur strictement positive est attendue)")
        elif vmax is not None and x > vmax:
            erreurs.append(f"{lib} : supérieur à {vmax:g}")
        elif reference is not None and m in reference.columns:
            ref = reference[reference["secteur_industriel"] == secteur][m].dropna()
            if len(ref) >= 8:
                q1, q3 = ref.quantile(0.25), ref.quantile(0.75)
                i = q3 - q1
                if x < q1 - 1.5 * i or x > q3 + 1.5 * i:
                    alertes.append(f"{lib} : valeur extrême pour le secteur (règle 1,5 × IQR)")
    if not erreurs:
        try:
            if float(valeurs["valeur_ajoutee_milliards_gnf"]) > float(valeurs["chiffre_affaires_milliards_gnf"]):
                alertes.append("Valeur ajoutée supérieure au chiffre d'affaires")
        except (KeyError, TypeError, ValueError):
            pass
    return erreurs, alertes


# ---------------------------------------------------------------- soumission
def soumettre(con, login, annee, region, secteur, valeurs, reference=None):
    """Un contributeur soumet les données de sa région. Retourne (id, erreurs, alertes)."""
    _exiger(con, login, "soumettre")
    u = utilisateur(con, login)
    if u["region"] != region:
        journaliser(con, login, "ACCES_REFUSE", "soumettre",
                    f"région {region} hors du périmètre de l'utilisateur ({u['region']})")
        raise PermissionError("Un contributeur ne peut soumettre que les données de sa région.")
    erreurs, alertes = controler(valeurs, secteur, reference)
    if erreurs:
        journaliser(con, login, "SOUMISSION_REJETEE_CONTROLE", f"{annee}/{region}/{secteur}", "; ".join(erreurs))
        return None, erreurs, alertes
    v = con.execute(
        "SELECT COALESCE(MAX(version),0) FROM soumissions WHERE annee=? AND region=? AND secteur=?",
        (annee, region, secteur)).fetchone()[0] + 1
    cur = con.execute(
        "INSERT INTO soumissions(annee,region,secteur,version,statut,auteur,date_soumission,alertes) VALUES(?,?,?,?,?,?,?,?)",
        (annee, region, secteur, v, "soumis", login, _now(), "; ".join(alertes)))
    sid = cur.lastrowid
    con.executemany("INSERT INTO valeurs VALUES(?,?,?)",
                    [(sid, m, float(valeurs[m])) for m in MESURES])
    con.commit()
    detail = f"version {v}" + (f", {len(alertes)} alerte(s)" if alertes else "")
    if v > 1:
        anc = con.execute(
            "SELECT s.id FROM soumissions s WHERE annee=? AND region=? AND secteur=? AND version=?",
            (annee, region, secteur, v - 1)).fetchone()
        diffs = []
        for m in MESURES:
            a = con.execute("SELECT valeur FROM valeurs WHERE soumission_id=? AND mesure=?", (anc["id"], m)).fetchone()
            if a and abs(a["valeur"] - float(valeurs[m])) > 1e-9:
                diffs.append(f"{m}: {a['valeur']:g} → {float(valeurs[m]):g}")
        detail += " ; modifications : " + (", ".join(diffs) if diffs else "aucune valeur modifiée")
        journaliser(con, login, "MODIFICATION", f"{annee}/{region}/{secteur}", detail)
    else:
        journaliser(con, login, "SOUMISSION", f"{annee}/{region}/{secteur}", detail)
    return sid, [], alertes


def lister(con, login, statut=None):
    _exiger(con, login, "consulter_soumissions")
    q = "SELECT * FROM soumissions"
    p = ()
    if statut:
        q += " WHERE statut=?"
        p = (statut,)
    rows = [dict(r) for r in con.execute(q + " ORDER BY id", p)]
    for r in rows:
        r["valeurs"] = {x["mesure"]: x["valeur"] for x in
                        con.execute("SELECT mesure,valeur FROM valeurs WHERE soumission_id=?", (r["id"],))}
    return rows


def decider(con, login, sid, decision, motif=""):
    """Le gestionnaire valide ou rejette une soumission."""
    _exiger(con, login, "valider")
    s = con.execute("SELECT * FROM soumissions WHERE id=?", (sid,)).fetchone()
    if not s or s["statut"] != "soumis":
        raise ValueError("Seule une soumission au statut « soumis » peut être traitée.")
    if decision not in ("valide", "rejete"):
        raise ValueError("Décision inconnue.")
    if decision == "rejete" and not motif.strip():
        raise ValueError("Un rejet doit être motivé.")
    con.execute("UPDATE soumissions SET statut=?, decideur_login=?, date_decision=?, motif=? WHERE id=?",
                (decision, login, _now(), motif, sid))
    con.commit()
    journaliser(con, login, "VALIDATION" if decision == "valide" else "REJET",
                f"{s['annee']}/{s['region']}/{s['secteur']} v{s['version']}", motif)


def publier(con, login):
    """Publie les soumissions validées ; retire de la diffusion les versions remplacées."""
    _exiger(con, login, "publier")
    a_pub = con.execute("SELECT * FROM soumissions WHERE statut='valide'").fetchall()
    for s in a_pub:
        con.execute("UPDATE soumissions SET statut='remplace' WHERE statut='publie' AND annee=? AND region=? AND secteur=?",
                    (s["annee"], s["region"], s["secteur"]))
        con.execute("UPDATE soumissions SET statut='publie', date_publication=? WHERE id=?", (_now(), s["id"]))
    con.commit()
    journaliser(con, login, "PUBLICATION", "", f"{len(a_pub)} soumission(s) publiée(s)")
    return len(a_pub)


def donnees_publiees(con):
    """Lignes publiées (diffusion) : accessible sans compte, sous forme agrégée côté interface."""
    rows = []
    for s in con.execute("SELECT * FROM soumissions WHERE statut='publie' ORDER BY annee,region,secteur"):
        r = {"annee": s["annee"], "region": s["region"], "secteur_industriel": s["secteur"],
             "version": s["version"], "date_publication": s["date_publication"]}
        for x in con.execute("SELECT mesure,valeur FROM valeurs WHERE soumission_id=?", (s["id"],)):
            r[x["mesure"]] = x["valeur"]
        rows.append(r)
    return rows



# ---------------------------------------------------------------- authentification
ITERATIONS = 240_000
MAX_ECHECS = 5
FENETRE_MIN = 10


def verifier_robustesse(mdp):
    """Retourne un message d'erreur si le mot de passe est trop faible, sinon None."""
    if len(mdp) < 10:
        return "Le mot de passe doit contenir au moins 10 caractères."
    if not re.search(r"[A-Za-z]", mdp) or not re.search(r"\d", mdp):
        return "Le mot de passe doit contenir au moins une lettre et un chiffre."
    return None


def _hacher(mdp, sel=None):
    sel = sel or os.urandom(16).hex()
    h = hashlib.pbkdf2_hmac("sha256", mdp.encode("utf-8"), bytes.fromhex(sel), ITERATIONS).hex()
    return sel, h


def _verifier(mdp, sel, h):
    if not sel or not h:
        return False
    _, calc = _hacher(mdp, sel)
    return hmac.compare_digest(calc, h)


def aucun_admin(con):
    """Vrai tant qu'aucun administrateur actif ne possède de mot de passe (première installation)."""
    return con.execute(
        "SELECT COUNT(*) FROM utilisateurs WHERE role='administrateur' AND actif=1 AND mdp_hash IS NOT NULL"
    ).fetchone()[0] == 0


def initialiser_admin(con, login, nom, mdp):
    """Crée (ou active) le premier compte administrateur. Refusé si un administrateur existe déjà."""
    if not aucun_admin(con):
        raise PermissionError("Un administrateur est déjà configuré.")
    err = verifier_robustesse(mdp)
    if err:
        raise ValueError(err)
    if not re.fullmatch(r"[a-z0-9_.-]{3,32}", login or ""):
        raise ValueError("Identifiant : 3 à 32 caractères (minuscules, chiffres, _ . -).")
    sel, h = _hacher(mdp)
    if utilisateur(con, login):
        con.execute("UPDATE utilisateurs SET nom=?, role='administrateur', region='', actif=1, mdp_hash=?, sel=?, doit_changer=0 WHERE login=?",
                    (nom, h, sel, login))
    else:
        con.execute("INSERT INTO utilisateurs(login,nom,role,region,mdp_hash,sel,doit_changer) VALUES(?,?,'administrateur','',?,?,0)",
                    (login, nom, h, sel))
    con.commit()
    journaliser(con, login, "INITIALISATION_ADMIN", login, "premier compte administrateur")


def _echecs_recents(con, login):
    depuis = (datetime.now() - timedelta(minutes=FENETRE_MIN)).isoformat(sep=" ", timespec="seconds")
    return con.execute(
        "SELECT COUNT(*) FROM journal WHERE action='LOGIN_ECHEC' AND utilisateur=? AND horodatage>=?",
        (login, depuis)).fetchone()[0]


def authentifier(con, login, mdp):
    """Retourne la ligne utilisateur si les identifiants sont valides, sinon None.

    Lève PermissionError si le compte est temporairement verrouillé après
    plusieurs échecs consécutifs. Les messages d'échec ne précisent pas si
    l'identifiant existe.
    """
    login = (login or "").strip().lower()
    if _echecs_recents(con, login) >= MAX_ECHECS:
        journaliser(con, login, "LOGIN_BLOQUE", "", f"plus de {MAX_ECHECS} échecs en {FENETRE_MIN} min")
        raise PermissionError(f"Trop de tentatives. Réessayez dans {FENETRE_MIN} minutes.")
    u = utilisateur(con, login)
    if u and u["actif"] and _verifier(mdp or "", u["sel"], u["mdp_hash"]):
        con.execute("UPDATE utilisateurs SET derniere_connexion=? WHERE login=?", (_now(), login))
        con.commit()
        journaliser(con, login, "LOGIN", "", "connexion réussie")
        return u
    # temps de calcul comparable si l'identifiant n'existe pas
    if not u:
        _hacher(mdp or "")
    journaliser(con, login, "LOGIN_ECHEC", "", "identifiants invalides ou compte désactivé")
    return None


def changer_mot_de_passe(con, login, ancien, nouveau):
    u = utilisateur(con, login)
    if not u or not _verifier(ancien or "", u["sel"], u["mdp_hash"]):
        journaliser(con, login, "CHANGEMENT_MDP_ECHEC", "", "ancien mot de passe incorrect")
        raise PermissionError("Ancien mot de passe incorrect.")
    err = verifier_robustesse(nouveau or "")
    if err:
        raise ValueError(err)
    if nouveau == ancien:
        raise ValueError("Le nouveau mot de passe doit être différent de l'ancien.")
    sel, h = _hacher(nouveau)
    con.execute("UPDATE utilisateurs SET mdp_hash=?, sel=?, doit_changer=0 WHERE login=?", (h, sel, login))
    con.commit()
    journaliser(con, login, "CHANGEMENT_MDP", login, "")


def reinitialiser_mot_de_passe(con, login, cible, mdp_temporaire):
    _exiger(con, login, "gerer_utilisateurs")
    if not utilisateur(con, cible):
        raise ValueError("Utilisateur inconnu.")
    err = verifier_robustesse(mdp_temporaire or "")
    if err:
        raise ValueError(err)
    sel, h = _hacher(mdp_temporaire)
    con.execute("UPDATE utilisateurs SET mdp_hash=?, sel=?, doit_changer=1 WHERE login=?", (h, sel, cible))
    con.commit()
    journaliser(con, login, "REINITIALISATION_MDP", cible, "mot de passe temporaire défini")


def semer_demo(con, mdp):
    """Crée les comptes de démonstration (réservé à un usage local ou de présentation)."""
    n = 0
    for login, nom, role, region in UTILISATEURS_DEMO:
        if not utilisateur(con, login):
            sel, h = _hacher(mdp)
            con.execute("INSERT INTO utilisateurs(login,nom,role,region,mdp_hash,sel,doit_changer) VALUES(?,?,?,?,?,?,0)",
                        (login, nom, role, region, h, sel))
            n += 1
        else:
            u = utilisateur(con, login)
            if not u["mdp_hash"]:
                sel, h = _hacher(mdp)
                con.execute("UPDATE utilisateurs SET mdp_hash=?, sel=?, doit_changer=0 WHERE login=?", (h, sel, login))
                n += 1
    con.commit()
    return n

# ---------------------------------------------------------------- utilisateurs
def lister_utilisateurs(con, login):
    _exiger(con, login, "gerer_utilisateurs")
    return [dict(r) for r in con.execute("SELECT login,nom,role,region,actif,derniere_connexion FROM utilisateurs ORDER BY login")]


def creer_utilisateur(con, login, nouveau, nom, role, region="", mdp_temporaire=None):
    """Crée un compte avec un mot de passe temporaire que l'utilisateur devra changer."""
    _exiger(con, login, "gerer_utilisateurs")
    if role not in ROLES:
        raise ValueError("Profil inconnu.")
    if role == "contributeur" and not region:
        raise ValueError("Un contributeur doit être rattaché à une région.")
    if not re.fullmatch(r"[a-z0-9_.-]{3,32}", nouveau or ""):
        raise ValueError("Identifiant : 3 à 32 caractères (minuscules, chiffres, _ . -).")
    if utilisateur(con, nouveau):
        raise ValueError("Identifiant déjà utilisé.")
    err = verifier_robustesse(mdp_temporaire or "")
    if err:
        raise ValueError(err)
    sel, h = _hacher(mdp_temporaire)
    con.execute("INSERT INTO utilisateurs(login,nom,role,region,mdp_hash,sel,doit_changer) VALUES(?,?,?,?,?,?,1)",
                (nouveau, nom, role, region, h, sel))
    con.commit()
    journaliser(con, login, "CREATION_UTILISATEUR", nouveau, f"profil {role}" + (f", région {region}" if region else ""))


def changer_role(con, login, cible, role, region=""):
    _exiger(con, login, "gerer_utilisateurs")
    u = utilisateur(con, cible)
    if not u or role not in ROLES:
        raise ValueError("Utilisateur ou profil inconnu.")
    con.execute("UPDATE utilisateurs SET role=?, region=? WHERE login=?", (role, region, cible))
    con.commit()
    journaliser(con, login, "CHANGEMENT_PROFIL", cible, f"{u['role']} → {role}")


def activer(con, login, cible, actif):
    _exiger(con, login, "gerer_utilisateurs")
    con.execute("UPDATE utilisateurs SET actif=? WHERE login=?", (1 if actif else 0, cible))
    con.commit()
    journaliser(con, login, "ACTIVATION_COMPTE" if actif else "DESACTIVATION_COMPTE", cible, "")
