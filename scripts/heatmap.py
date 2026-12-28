#!/usr/bin/env python3
"""Génère heatmap.svg — heatmap de contributions animée.

Effet : « onde de chaleur » — une pulsation lumineuse (or) parcourt la grille
de gauche à droite (avec un léger effet de diagonale), plus vive sur les jours
où il y a des commits. Direction artistique John Wick.

- Avec HEATMAP_TOKEN (PAT de l'utilisateur) : récupère l'année de contributions
  via GraphQL — inclut les contributions PUBLIQUES ET PRIVÉES.
- Avec GITHUB_TOKEN (workflow) : idem, mais limité aux repos accessibles au bot.
- Sans token / erreur : grille vide propre (placeholder), remplie par le workflow.

Usage :  python3 scripts/heatmap.py
Env     :  PROFILE_USER, HEATMAP_TOKEN (PAT, optionnel), GITHUB_TOKEN (optionnel),
           OUT (défaut heatmap.svg)
"""
import os, sys, json, datetime, urllib.request

PROFILE_USER = os.environ.get("PROFILE_USER", "mdeniard")
# Un PAT de l'utilisateur (HEATMAP_TOKEN) voit aussi les contributions privées ;
# le GITHUB_TOKEN du workflow ne voit que les repos accessibles au bot.
TOKEN    = os.environ.get("HEATMAP_TOKEN", "") or os.environ.get("GITHUB_TOKEN", "")
OUT      = os.environ.get("OUT", "heatmap.svg")
TODAY    = datetime.date.today()
T        = 6.0            # période de l'onde, en secondes

# ---------------- palette (John Wick) ----------------
BG    = "#0A0A0C"
C0    = "#15151A"   # 0
C1    = "#4A0D12"   # 1
C2    = "#7A0E16"   # 2
C3    = "#B3121F"   # 3
C4    = "#E63946"   # 4
C5    = "#D4AF37"   # 5+  (or — chaleur max)
GLOW  = "#FFD700"   # crête de l'onde
MUTED = "#8A8F98"
GOLD  = "#C9A227"

def cell_color(c):
    if c <= 0: return C0
    if c == 1: return C1
    if c == 2: return C2
    if c == 3: return C3
    if c == 4: return C4
    return C5

def glow_peak(c):
    # l'onde est plus vive sur les jours actifs
    return min(0.92, 0.10 + 0.16 * c)

# ---------------- données ----------------
def fetch_graphql():
    frm = (TODAY - datetime.timedelta(days=364)).isoformat() + "T00:00:00Z"
    # On requête par login (et non `viewer`) : dans un workflow, le token est
    # celui de github-actions[bot] ; `user(login:)` renvoie les contributions
    # publiques de l'utilisateur visé (ici PROFILE_USER).
    q = ("query($login: String!, $from: DateTime!)"
         "{user(login:$login){contributionsCollection(from:$from)"
                  "{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"login": PROFILE_USER, "from": frm}}).encode(),
        headers={"Authorization": "bearer " + TOKEN, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "data" not in data:
        # L'API a répondu mais rejette la requête : on garde le message exact.
        raise RuntimeError("GraphQL: " + json.dumps(
            data.get("errors", data), ensure_ascii=False)[:400])
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    counts = {}
    for w in weeks:
        for d in w["contributionDays"]:
            counts[d["date"]] = int(d["contributionCount"])
    return counts

def fetch_public():
    """≈90 jours d'activité PUBLIQUE (commits) sans token — best effort local."""
    from collections import defaultdict
    counts = defaultdict(int)
    for page in range(1, 6):
        u = f"https://api.github.com/users/{PROFILE_USER}/events/public?per_page=100&page={page}"
        req = urllib.request.Request(u, headers={"User-Agent": "heatmap", "Accept": "application/vnd.github+json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                ev = json.load(r)
        except Exception:
            break
        if not ev:
            break
        for e in ev:
            if e.get("type") == "PushEvent":
                day = e["created_at"][:10]
                n = len(e.get("payload", {}).get("commits", []))
                counts[day] += max(n, 1)   # un push compte au moins 1 commit
        if len(ev) < 100:
            break
    return dict(counts)

def token_kind():
    """Déduit le type de token (affichage + diagnostic)."""
    if TOKEN.startswith(("ghp_", "github_pat_")):
        return "PAT @mdeniard (public + privé)"
    if TOKEN.startswith(("ghs_", "eyJ")):
        return "token GitHub Actions (public)"
    return "token"

def fetch_counts():
    """Renvoie ({date: count}, source). Lève une exception en cas d'échec
    (le run Actions sera alors marqué en échec — signal clair)."""
    if not TOKEN:
        return fetch_public(), "public (sans token)"
    try:
        return fetch_graphql(), token_kind()
    except Exception as ex:
        print(f"ERREUR: fetch GraphQL échoué : {ex}\n"
              f"  type de token détecté : {token_kind()!r}, longueur={len(TOKEN)}",
              file=sys.stderr)
        raise

# ---------------- grille (colonnes = semaines, lignes = Lun..Dim) ----------------
def grid_start():
    return TODAY - datetime.timedelta(days=TODAY.weekday()) - datetime.timedelta(weeks=52)

def build_grid(counts):
    start = grid_start()
    grid, col, d = [], [], start
    while d <= TODAY:
        if d.weekday() == 0 and col:
            grid.append(col); col = []
        col.append(counts.get(d.isoformat(), 0))
        d += datetime.timedelta(days=1)
    if col:
        col += [0] * (7 - len(col))    # complète la semaine en cours
        grid.append(col)
    return grid

# ---------------- rendu ----------------
MONTHS = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin",
          "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]
PITCH, CELL = 15, 11
LEFT, TOP = 36, 40

def render(grid, total=None, source=None):
    N = len(grid)
    W = LEFT + N * PITCH - (PITCH - CELL) + 14
    H = TOP + 7 * PITCH - (PITCH - CELL) + 34
    s = []
    s.append(f'<svg viewBox="0 0 {W} {H}" width="100%" xmlns="http://www.w3.org/2000/svg" '
             f'role="img" aria-label="Heatmap des contributions">')
    s.append(f'<title>Heatmap des contributions — {PROFILE_USER}</title>')
    s.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')

    # titre
    s.append(f'<text x="{LEFT}" y="18" font-family="Helvetica, Arial, sans-serif" '
             f'font-size="12" letter-spacing="3" fill="{GOLD}">ACTIVITÉ</text>')

    # légende (moins -> plus)
    sw = [C0, C1, C2, C3, C5]
    lx = W - 14 - 5 * 10
    s.append(f'<text x="{lx - 34}" y="18" font-family="Helvetica, Arial, sans-serif" '
             f'font-size="9" fill="{MUTED}">moins</text>')
    for i in range(5):
        s.append(f'<rect x="{lx + i * 10}" y="10" width="8" height="8" rx="2" fill="{sw[i]}"/>')
    s.append(f'<text x="{lx + 5 * 10 + 6}" y="18" font-family="Helvetica, Arial, sans-serif" '
             f'font-size="9" fill="{MUTED}">plus</text>')

    # labels de mois
    start = grid_start()
    prev = None
    for c in range(N):
        m = (start + datetime.timedelta(weeks=c)).month
        if c == 0 or m != prev:
            s.append(f'<text x="{LEFT + c * PITCH}" y="{TOP - 8}" '
                     f'font-family="Helvetica, Arial, sans-serif" font-size="9" '
                     f'fill="{MUTED}">{MONTHS[m - 1]}</text>')
        prev = m

    # labels de jours (Lun / Mer / Ven)
    for r, lab in ((0, "Lun"), (2, "Mer"), (4, "Ven")):
        s.append(f'<text x="{LEFT - 8}" y="{TOP + r * PITCH + CELL / 2 + 3:.1f}" text-anchor="end" '
                 f'font-family="Helvetica, Arial, sans-serif" font-size="8" fill="{MUTED}">{lab}</text>')

    # cellules + onde de chaleur
    STEP = T / (N + 6 * 0.22)
    for c in range(N):
        for r in range(7):
            cnt = grid[c][r] if r < len(grid[c]) else 0
            x = LEFT + c * PITCH
            y = TOP + r * PITCH
            s.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" '
                     f'fill="{cell_color(cnt)}"/>')
            begin = (c + r * 0.22) * STEP - T     # négatif => onde déjà établie à t=0
            s.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" '
                     f'fill="{GLOW}" opacity="0">'
                     f'<animate attributeName="opacity" values="0;{glow_peak(cnt):.2f};0" '
                     f'keyTimes="0;0.5;1" calcMode="spline" '
                     f'keySplines="0.4 0 0.6 1;0.4 0 0.6 1" dur="{T:g}s" '
                     f'begin="{begin:.3f}s" repeatCount="indefinite"/></rect>')

    # légende diagnostique : total, source des données, date
    if total is not None or source:
        cap = f"{total if total is not None else '?'} contributions · " \
              f"{source or '?'} · {TODAY:%d/%m/%Y}"
        s.append(f'<text x="{W - 14}" y="{H - 8}" text-anchor="end" '
                 f'font-family="Helvetica, Arial, sans-serif" font-size="9" '
                 f'fill="{MUTED}">{cap}</text>')

    s.append('</svg>')
    return "\n".join(s)

def main():
    try:
        counts, source = fetch_counts()
    except Exception as ex:
        # Échec : générer un SVG portant le message d'erreur en légende
        # (le workflow le commit, donc on peut le lire sur le raw) et
        # marquer le run en échec.
        msg = str(ex)
        if len(msg) > 140:
            msg = msg[:137] + "…"
        svg = render(build_grid({}), total=0, source="ERREUR : " + msg)
        with open(OUT, "w", encoding="utf-8") as f:
            f.write(svg)
        print("fetch échoué :", ex, file=sys.stderr)
        sys.exit(1)
    grid = build_grid(counts)
    total = sum(sum(col) for col in grid)
    svg = render(grid, total=total, source=source)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"heatmap.svg : {len(grid)} colonnes, {total} contributions, "
          f"source={source}, {len(svg) / 1024:.0f} Ko")

if __name__ == "__main__":
    main()
