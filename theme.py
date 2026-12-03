"""Thème et composants visuels du portail ONIG."""
import streamlit as st

VERT, JAUNE, ROUGE = "#009460", "#FCD116", "#CE1126"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root{
  --vert:#009460; --vert-fonce:#064E3B; --vert-clair:#E6F5EE; --jaune:#FCD116; --rouge:#CE1126;
  --encre:#0F1F1A; --gris:#5B6B65; --bord:#E3EAE6; --fond:#F6F9F7; --rayon:16px;
  --ombre:0 1px 2px rgba(6,78,59,.06),0 8px 24px rgba(6,78,59,.06);
  --ombre-h:0 2px 4px rgba(6,78,59,.08),0 16px 36px rgba(6,78,59,.12);
}
html,body,[class*="css"],.stMarkdown,.stApp{font-family:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif;}
.stApp{background:var(--fond);}
header[data-testid="stHeader"]{background:transparent;}
#MainMenu,footer{visibility:hidden;}
.block-container{padding-top:2rem;padding-bottom:3rem;max-width:1220px;}
h1,h2,h3{letter-spacing:-.02em;color:var(--encre);}

/* sidebar */
section[data-testid="stSidebar"]{background:#fff;border-right:1px solid var(--bord);}
section[data-testid="stSidebar"] .block-container{padding-top:1rem;}
.brand{display:flex;align-items:center;gap:12px;padding:6px 4px 18px 4px;}
.brand-logo{width:42px;height:42px;border-radius:12px;background:linear-gradient(135deg,var(--vert),var(--vert-fonce));
  color:#fff;font-weight:800;font-size:15px;display:flex;align-items:center;justify-content:center;letter-spacing:.5px;
  box-shadow:0 6px 16px rgba(0,148,96,.35);}
.brand-name{font-weight:800;font-size:17px;line-height:1.1;color:var(--encre);}
.brand-sub{font-size:10.5px;color:var(--gris);letter-spacing:.06em;text-transform:uppercase;margin-top:3px;}
.flagbar{height:4px;border-radius:4px;background:linear-gradient(90deg,var(--rouge) 33%,var(--jaune) 33% 66%,var(--vert) 66%);margin:0 4px 14px 4px;}
.usercard{border:1px solid var(--bord);border-radius:14px;padding:12px 14px;background:var(--fond);margin:6px 0 10px 0;}
.usercard .u-nom{font-weight:700;font-size:14px;color:var(--encre);}
.usercard .u-role{font-size:12px;color:var(--gris);margin-top:2px;}
.sidefoot{font-size:11.5px;color:var(--gris);line-height:1.6;padding:10px 4px;}

/* hero */
.hero{position:relative;overflow:hidden;border-radius:24px;padding:46px 48px;margin-bottom:28px;color:#fff;
  background:radial-gradient(1200px 400px at 90% -10%,rgba(252,209,22,.28),transparent 60%),
             radial-gradient(800px 380px at -10% 110%,rgba(206,17,38,.22),transparent 60%),
             linear-gradient(135deg,#064E3B 0%,#009460 100%);
  box-shadow:0 18px 50px rgba(6,78,59,.28);}
.hero:after{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.10) 1px,transparent 1px);
  background-size:22px 22px;mask-image:linear-gradient(120deg,transparent 35%,#000);-webkit-mask-image:linear-gradient(120deg,transparent 35%,#000);}
.hero *{position:relative;z-index:1;}
.hero-tag{display:inline-block;font-size:11.5px;font-weight:700;letter-spacing:.14em;padding:6px 12px;border-radius:999px;
  background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.25);margin-bottom:18px;}
.hero h1{color:#fff !important;font-size:2.5rem;font-weight:800;line-height:1.12;margin:0 0 14px 0;max-width:760px;}
.hero p{color:rgba(255,255,255,.88);font-size:1.05rem;max-width:720px;line-height:1.6;margin:0;}

/* en-tête de page */
.page-head{margin:4px 0 22px 0;}
.page-head .kicker{font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--vert);}
.page-head h2{font-size:1.9rem;font-weight:800;margin:4px 0 6px 0;}
.page-head p{color:var(--gris);margin:0;font-size:1rem;}
.section-title{font-size:1.25rem;font-weight:700;margin:30px 0 12px 0;color:var(--encre);display:flex;align-items:center;gap:10px;}
.section-title:before{content:"";width:5px;height:20px;border-radius:3px;background:var(--vert);}

/* cartes */
.kpi{background:#fff;border:1px solid var(--bord);border-radius:var(--rayon);padding:20px 22px;box-shadow:var(--ombre);
  transition:transform .18s ease,box-shadow .18s ease;position:relative;overflow:hidden;}
.kpi:hover{transform:translateY(-3px);box-shadow:var(--ombre-h);}
.kpi:before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--vert);}
.kpi.jaune:before{background:var(--jaune);} .kpi.rouge:before{background:var(--rouge);}
.kpi .ico{font-size:22px;margin-bottom:6px;}
.kpi .lab{font-size:12px;font-weight:600;color:var(--gris);text-transform:uppercase;letter-spacing:.07em;}
.kpi .val{font-size:2rem;font-weight:800;color:var(--encre);line-height:1.15;margin:6px 0 2px 0;}
.kpi .des{font-size:12.5px;color:var(--gris);}
.card{background:#fff;border:1px solid var(--bord);border-radius:var(--rayon);padding:24px 26px;box-shadow:var(--ombre);margin-bottom:18px;
  transition:transform .18s ease,box-shadow .18s ease;}
.card:hover{box-shadow:var(--ombre-h);}
.card h3{font-size:1.1rem;font-weight:700;margin:0 0 10px 0;}
.card p{color:#33433D;line-height:1.65;margin:0 0 10px 0;}
.card .ico{width:44px;height:44px;border-radius:12px;background:var(--vert-clair);display:flex;align-items:center;justify-content:center;font-size:22px;margin-bottom:12px;}
.badge{display:inline-block;font-size:12px;font-weight:600;padding:5px 12px;border-radius:999px;background:var(--vert-clair);color:var(--vert-fonce);}
.badge.admin{background:#FFF6CC;color:#7A5B00;} .badge.rouge{background:#FDE8EA;color:#9B0E1F;}

/* tableaux */
.obs-table{width:100%;border-collapse:separate;border-spacing:0;background:#fff;border:1px solid var(--bord);border-radius:14px;overflow:hidden;box-shadow:var(--ombre);font-size:14px;}
.obs-table th{background:var(--vert-fonce);color:#fff;text-align:left;padding:12px 16px;font-weight:600;font-size:12.5px;letter-spacing:.04em;}
.obs-table td{padding:11px 16px;border-top:1px solid var(--bord);color:#26352F;}
.obs-table tr:hover td{background:var(--vert-clair);}

/* connexion */
.login-wrap{max-width:440px;margin:6vh auto 0 auto;}
.login-card{background:#fff;border:1px solid var(--bord);border-radius:24px;padding:34px 34px 20px 34px;box-shadow:var(--ombre-h);}
.login-card h2{margin:0 0 4px 0;font-weight:800;}
.login-card p{color:var(--gris);margin:0 0 14px 0;}

/* widgets */
.stButton>button,.stDownloadButton>button,.stFormSubmitButton>button,.stLinkButton>a{border-radius:12px;font-weight:600;border:1px solid var(--bord);
  transition:all .15s ease;}
.stButton>button:hover,.stFormSubmitButton>button:hover{border-color:var(--vert);color:var(--vert);transform:translateY(-1px);}
.stButton>button[kind="primary"],.stFormSubmitButton>button[kind="primary"],.stLinkButton>a[kind="primary"]{background:var(--vert);color:#fff;border-color:var(--vert);}
.stButton>button[kind="primary"]:hover,.stFormSubmitButton>button[kind="primary"]:hover{background:var(--vert-fonce);color:#fff;}
div[data-testid="stForm"]{background:#fff;border:1px solid var(--bord);border-radius:var(--rayon);padding:20px;box-shadow:var(--ombre);}
div[data-testid="stExpander"]{background:#fff;border:1px solid var(--bord);border-radius:14px;box-shadow:var(--ombre);}
div[data-testid="stDataFrame"]{border:1px solid var(--bord);border-radius:14px;overflow:hidden;}
div[data-testid="stTabs"] button{font-weight:600;}
.footer{margin-top:48px;padding:22px 0 6px 0;border-top:1px solid var(--bord);text-align:center;color:var(--gris);font-size:12.5px;line-height:1.7;}
@media (max-width:820px){.hero{padding:30px 24px;}.hero h1{font-size:1.75rem;}.block-container{padding-left:1rem;padding-right:1rem;}}

/* ===== look moderne : épuré, plat, typographie forte ===== */
:root{--ombre:0 1px 2px rgba(15,31,26,.04);--ombre-h:0 1px 2px rgba(15,31,26,.04),0 10px 30px rgba(15,31,26,.07);--rayon:14px;}
.stApp{background:#FAFBFA;}
.block-container{max-width:1160px;padding-top:2.4rem;}
h1,h2,h3{font-weight:800;}
section[data-testid="stSidebar"]{background:#fff;}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]{border-radius:10px;font-weight:500;}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"]{background:var(--vert-clair);color:var(--vert-fonce);font-weight:700;}
section[data-testid="stSidebar"] [data-testid="stSidebarNavSeparator"],section[data-testid="stSidebar"] header{font-size:11px;}
.hero{border-radius:20px;padding:56px 56px 52px 56px;background:
   radial-gradient(900px 340px at 100% 0%,rgba(252,209,22,.18),transparent 60%),
   linear-gradient(120deg,#05261D 0%,#064E3B 55%,#0A7A56 100%);box-shadow:none;}
.hero:after{opacity:.6}
.hero-tag{background:transparent;border:1px solid rgba(255,255,255,.28);font-size:11px;letter-spacing:.18em;font-weight:600;}
.hero h1{font-size:3rem;letter-spacing:-.035em;max-width:820px;}
.hero p{font-size:1.1rem;color:rgba(255,255,255,.78);}
.page-head h2{font-size:2.2rem;letter-spacing:-.035em;}
.page-head .kicker{font-size:11.5px;letter-spacing:.18em;}
.section-title{font-size:1.1rem;font-weight:700;margin:34px 0 14px 0;}
.section-title:before{width:3px;height:16px;}
.kpi{padding:22px 24px;box-shadow:none;border-radius:var(--rayon);}
.kpi:before{display:none;}
.kpi:hover,.card:hover{transform:none;box-shadow:var(--ombre-h);}
.kpi .lab{font-size:11px;letter-spacing:.12em;color:var(--gris);}
.kpi .val{font-size:2.4rem;font-weight:800;letter-spacing:-.04em;margin:10px 0 4px 0;}
.kpi .des{font-size:12.5px;}
.kpi .ico,.card .ico{display:none;}
.kpi{border-top:3px solid var(--vert);} .kpi.jaune{border-top-color:var(--jaune);} .kpi.rouge{border-top-color:var(--rouge);}
.card{box-shadow:none;padding:26px 28px;}
.card h3{font-size:1.05rem;}
.obs-table{box-shadow:none;border-radius:12px;}
.obs-table th{background:#F0F5F2;color:#33433D;text-transform:uppercase;font-size:11px;letter-spacing:.1em;}
.obs-table tr:hover td{background:#F7FAF8;}
.badge{font-size:11.5px;letter-spacing:.02em;}
div[data-testid="stForm"],div[data-testid="stExpander"]{box-shadow:none;}
.stButton>button[kind="primary"],.stFormSubmitButton>button[kind="primary"]{border-radius:10px;padding:.5rem 1.2rem;}
.login-card{box-shadow:none;border-radius:20px;}

/* ===== palette marine + vert (charte retenue) ===== */
:root{--marine:#0F1E33;--marine2:#17405C;--encre:#0F1E33;--vert-fonce:#0F1E33;--vert-clair:#E3F3EC;--gris:#5E6B7C;--bord:#E1E7EE;}
.stApp{background:#F4F6F9;}
h1,h2,h3,.page-head h2,.section-title,.kpi .val,.card h3{color:var(--marine);}
.page-head .kicker{color:#009460;}
section[data-testid="stSidebar"]{background:var(--marine);border-right:none;}
section[data-testid="stSidebar"] *{color:#D5DEEA;}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]{border-radius:10px;padding:.45rem .7rem;font-weight:500;}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover{background:rgba(255,255,255,.07);}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"]{background:rgba(0,168,107,.20);box-shadow:inset 3px 0 0 #00B87A;}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] *{color:#fff;font-weight:700;}
section[data-testid="stSidebar"] [data-testid="stNavSectionHeader"],section[data-testid="stSidebar"] [data-testid="stNavSectionHeader"] *{color:#7F93AD;font-size:11px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;}
section[data-testid="stSidebar"] hr{border-color:rgba(255,255,255,.1);}
section[data-testid="stSidebar"] .stButton>button{background:transparent;border:1px solid rgba(255,255,255,.28);color:#fff;}
section[data-testid="stSidebar"] .stButton>button:hover{border-color:#00B87A;color:#00B87A;background:rgba(0,184,122,.08);}
.usercard{background:rgba(255,255,255,.06);border-color:rgba(255,255,255,.12);}
.usercard .u-nom{color:#fff;} .usercard .u-role{color:#9FB2C8;}
.sidefoot{color:#7F93AD;border-top:1px solid rgba(255,255,255,.1);margin-top:12px;}
.hero{background:radial-gradient(900px 360px at 100% 0%,rgba(0,184,122,.20),transparent 60%),
      linear-gradient(120deg,#0B1726 0%,#12263F 55%,#17405C 100%);border-bottom:4px solid #009460;border-radius:20px;}
.hero-tag{border-color:rgba(255,255,255,.3);}
.obs-table th{background:var(--marine);color:#fff;}
.obs-table tr:hover td{background:#F2F6FA;}
.badge{background:var(--vert-clair);color:#0B5C3F;}
.stButton>button[kind="primary"],.stFormSubmitButton>button[kind="primary"],.stLinkButton>a[kind="primary"]{background:#009460;border-color:#009460;}
.stButton>button[kind="primary"]:hover,.stFormSubmitButton>button[kind="primary"]:hover{background:var(--marine);border-color:var(--marine);}
.login-card h2{color:var(--marine);}
</style>
"""


def appliquer():
    st.markdown(CSS, unsafe_allow_html=True)


def logo():
    """Logo vectoriel affiché en tête de la barre latérale (Streamlit >= 1.35)."""
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' width='220' height='56' viewBox='0 0 220 56'>"
           "<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#0A7A56'/>"
           "<stop offset='1' stop-color='#064E3B'/></linearGradient></defs>"
           "<rect x='2' y='8' width='40' height='40' rx='11' fill='url(#g)'/>"
           "<text x='22' y='33' text-anchor='middle' font-family='Helvetica,Arial,sans-serif' font-weight='800' "
           "font-size='13' fill='white'>ONIG</text>"
           "<text x='54' y='26' font-family='Helvetica,Arial,sans-serif' font-weight='800' font-size='17' fill='#FFFFFF'>Observatoire</text>"
           "<text x='54' y='42' font-family='Helvetica,Arial,sans-serif' font-weight='600' font-size='9.5' letter-spacing='1.4' fill='#8FA3BC'>INDUSTRIE · GUINÉE</text>"
           "<rect x='2' y='52' width='13' height='3' fill='#CE1126'/><rect x='15' y='52' width='13' height='3' fill='#FCD116'/>"
           "<rect x='28' y='52' width='14' height='3' fill='#009460'/></svg>")
    import urllib.parse
    uri = "data:image/svg+xml;utf8," + urllib.parse.quote(svg)
    if hasattr(st, "logo"):
        try:
            st.logo(uri, size="large")
        except TypeError:
            st.logo(uri)


def marque():
    st.markdown(
        '<div class="brand"><div class="brand-logo">ONIG</div><div>'
        '<div class="brand-name">Observatoire</div>'
        '<div class="brand-sub">Industrie · Guinée</div></div></div><div class="flagbar"></div>',
        unsafe_allow_html=True)


def hero(tag, titre, texte):
    st.markdown(f'<div class="hero"><div class="hero-tag">{tag}</div><h1>{titre}</h1><p>{texte}</p></div>',
                unsafe_allow_html=True)


def titre(titre, description=None, repere=None):
    h = '<div class="page-head">'
    if repere:
        h += f'<div class="kicker">{repere}</div>'
    h += f"<h2>{titre}</h2>"
    if description:
        h += f"<p>{description}</p>"
    st.markdown(h + "</div>", unsafe_allow_html=True)


def section(texte):
    st.markdown(f'<div class="section-title">{texte}</div>', unsafe_allow_html=True)


def kpi(libelle, valeur, description, icone="", couleur=""):
    st.markdown(
        f'<div class="kpi {couleur}"><div class="ico">{icone}</div><div class="lab">{libelle}</div>'
        f'<div class="val">{valeur}</div><div class="des">{description}</div></div>',
        unsafe_allow_html=True)


def carte(titre_, *paragraphes, icone="", badge=None):
    h = '<div class="card">'
    if icone:
        h += f'<div class="ico">{icone}</div>'
    h += f"<h3>{titre_}</h3>" + "".join(f"<p>{p}</p>" for p in paragraphes)
    if badge:
        h += f'<span class="badge">{badge}</span>'
    st.markdown(h + "</div>", unsafe_allow_html=True)


def tableau(entetes, lignes):
    h = ['<table class="obs-table"><thead><tr>'] + [f"<th>{e}</th>" for e in entetes] + ["</tr></thead><tbody>"]
    for l in lignes:
        h.append("<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>")
    h.append("</tbody></table>")
    st.markdown("".join(h), unsafe_allow_html=True)


def bandeau(texte, admin=True):
    st.markdown(f'<span class="badge {"admin" if admin else ""}">{texte}</span>', unsafe_allow_html=True)


def pied():
    st.markdown(
        '<div class="footer"><strong>ONIG — Observatoire National de l\'Industrie de la Guinée</strong><br>'
        "Prototype académique · Master 2 Statistique et Informatique Décisionnelle (UADB)<br>"
        "Données synthétiques à des fins de démonstration · © 2026</div>",
        unsafe_allow_html=True)
