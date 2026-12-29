#!/usr/bin/env python3
"""Génère les cartes projets (assets/cards/carte-N.svg) — DA « Continental ».

Style « carte de recherche » PLEINE LARGEUR : fond sombre, double fine
bordure or, icône dessinée main (traits or), titre + badge de statut,
ligne rouge d'accent, description, tags technos.

Usage :  python3 scripts/cards.py
Modifier la liste SPECS ci-dessous pour changer les cartes.
"""
import os, textwrap

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "assets", "cards")

# palette (John Wick / Continental)
BG      = "#0D0D0F"
BORDER  = "#C9A227"
RED     = "#E63946"
TEXT    = "#EDEDEF"
MUTED   = "#8A8F98"
GOLD    = "#C9A227"
DIVIDER = "#26262B"

W, H = 960, 200

# icônes : tracés dans une boîte 32x32 (traits or)
ICONS = {
    "code": (
        'M11 8 L4 16 L11 24'
        'M21 8 L28 16 L21 24'
        'M18 6 L14 26'
    ),
    "chart": (
        'M4 28 H28'
        'M9 28 V18 M16 28 V10 M23 28 V22'
    ),
    "database": (
        'M5 8 a11 4 0 1 0 22 0 a11 4 0 1 0 -22 0'
        'M5 8 V24 a11 4 0 0 0 22 0 V8'
        'M5 16 a11 4 0 0 0 22 0'
    ),
    "nodes": (
        'M8 8 L24 10 M8 8 L12 24 M12 24 L26 24 M24 10 L26 24'
        'M8 8 a2.5 2.5 0 1 0 0.01 0 M24 10 a2.5 2.5 0 1 0 0.01 0'
        'M12 24 a2.5 2.5 0 1 0 0.01 0 M26 24 a2.5 2.5 0 1 0 0.01 0'
    ),
}

BADGES = {
    "EN DEV":   (BORDER, BORDER, "none"),      # (bordure, texte, fond)
    "FINI":     (RED, "#0A0A0C", RED),
    "PRIVÉ":    ("#4A4F58", MUTED, "none"),
    "EN PAUSE": ("#7A0C14", "#B3121F", "none"),
}

SPECS = [
    {
        "slug": "carte-1",
        "title": "PROJET ALPHA",
        "status": "EN DEV",
        "icon": "code",
        "desc": "Application web de gestion de projets, construite en équipe pour le module IT d'ENSAI. Back-end Python, base de données relationnelle, interface de suivi des sprints.",
        "tags": "PYTHON · SQL · OCAML",
    },
    {
        "slug": "carte-2",
        "title": "PROJET BETA",
        "status": "FINI",
        "icon": "chart",
        "desc": "Analyse statistique de données financières avec modèles prédictifs et visualisations. Rapport complet, code reproductible et notebook documenté.",
        "tags": "R · PANDAS · SQL",
    },
    {
        "slug": "carte-3",
        "title": "PROJET GAMMA",
        "status": "EN DEV",
        "icon": "database",
        "desc": "Outil de visualisation de données sur carte interactive, avec calques et filtres temporels. Import GeoJSON, zoom fluide et export des vues.",
        "tags": "PYTHON · D3 · SQL",
    },
    {
        "slug": "carte-4",
        "title": "PROJET DELTA",
        "status": "PRIVÉ",
        "icon": "nodes",
        "desc": "Mini-jeu en OCaml : moteur de rendu maison, contrôles clavier et IA adverse simple. Projet perso pour creuser la programmation fonctionnelle.",
        "tags": "OCAML · SDL",
    },
]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def badge(text, x_right, y):
    bw = len(text) * 6.4 + 16
    bx = x_right - bw
    stroke, fill_txt, fill_bg = BADGES[text]
    bg_attr = f'fill="{fill_bg}"' if fill_bg != "none" else "fill=\"none\""
    return (f'<rect x="{bx:.0f}" y="{y}" width="{bw:.0f}" height="18" rx="3" '
            f'stroke="{stroke}" stroke-width="1" {bg_attr}/>'
            f'<text x="{bx + bw / 2:.0f}" y="{y + 12.5}" text-anchor="middle" '
            f'font-family="Helvetica, Arial, sans-serif" font-size="9.5" '
            f'font-weight="bold" letter-spacing="1.5" fill="{fill_txt}">{text}</text>')


def render(spec):
    lines = []
    s = lines.append
    s(f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" '
      f'role="img" aria-label="{esc(spec["title"])}">')
    s(f'<title>{esc(spec["title"])} — carte projet</title>')
    # fond + double bordure (style Continental)
    s(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
    s(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="none" '
      f'stroke="{BORDER}" stroke-width="1" opacity="0.9"/>')
    s(f'<rect x="4.5" y="4.5" width="{W - 9}" height="{H - 9}" fill="none" '
      f'stroke="{BORDER}" stroke-width="0.5" opacity="0.35"/>')
    # icône (boîte 32x32 mise à l'échelle 1.5 -> 48px, décalée 28,28)
    s(f'<g transform="translate(28,28) scale(1.5)" stroke="{GOLD}" '
      f'stroke-width="1.3" fill="none" stroke-linecap="round" '
      f'stroke-linejoin="round">')
    s(f'  <path d="{ICONS[spec["icon"]]}"/>')
    s('</g>')
    # cadre fin autour de l'icône
    s(f'<rect x="24" y="24" width="56" height="56" fill="none" '
      f'stroke="{BORDER}" stroke-width="0.5" opacity="0.4"/>')
    # titre
    s(f'<text x="96" y="58" font-family="Helvetica, Arial, sans-serif" '
      f'font-size="20" font-weight="bold" letter-spacing="3" fill="{TEXT}">'
      f'{esc(spec["title"])}</text>')
    # ligne rouge d'accent sous le titre
    s(f'<line x1="96" y1="70" x2="142" y2="70" stroke="{RED}" stroke-width="3"/>')
    # badge de statut (à droite)
    s(badge(spec["status"], W - 28, 36))
    # description (2 lignes max)
    wrapped = textwrap.wrap(spec["desc"], width=100)[:2]
    for i, ln in enumerate(wrapped):
        s(f'<text x="96" y="{102 + i * 20}" font-family="Helvetica, Arial, sans-serif" '
          f'font-size="13" fill="{MUTED}">{esc(ln)}</text>')
    # séparateur + tags
    s(f'<line x1="28" y1="152" x2="{W - 28}" y2="152" stroke="{DIVIDER}" stroke-width="1"/>')
    s(f'<text x="96" y="178" font-family="Helvetica, Arial, sans-serif" '
      f'font-size="11" letter-spacing="2" fill="{GOLD}">{esc(spec["tags"])}</text>')
    s('</svg>')
    return "\n".join(lines)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for spec in SPECS:
        path = os.path.join(OUT_DIR, spec["slug"] + ".svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(render(spec))
        print(f"  généré : {path}")


if __name__ == "__main__":
    main()
