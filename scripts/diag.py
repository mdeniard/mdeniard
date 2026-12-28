#!/usr/bin/env python3
"""Diagnostic v2 (adaptatif) : introspecte le schéma GraphQL GitHub ACTUEL,
trouve les noms de champs réels de la structure contributions, et teste la
requête reconstituée. Écrit le résultat dans DIAG_OUT.

Temporaire : supprimé une fois le fix appliqué.
"""
import os, json, urllib.request

TOKEN = os.environ.get("HEATMAP_TOKEN", "") or os.environ.get("GITHUB_TOKEN", "")
OUT = os.environ.get("DIAG_OUT", "diag.txt")

def gql(query, variables=None):
    payload = {"query": query}
    if variables:
        payload["variables"] = variables
    headers = {"User-Agent": "diag", "Content-Type": "application/json"}
    if TOKEN:
        headers["Authorization"] = "bearer " + TOKEN
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps(payload).encode(), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except Exception as e:
        return {"error": str(e)}

out = []
def section(t): out.append(f"\n===== {t} =====")
def add(s=""): out.append(s)

def typename(t):
    cur = t
    while cur:
        if cur.get("name"):
            return cur["name"]
        cur = cur.get("ofType")
    return None

def type_fields(name):
    """Renvoie [(field_name, target_type)] ou None si type inconnu.
    ofType à 3 niveaux (NON_NULL -> LIST -> NON_NULL -> Object)."""
    d = gql('query { __type(name: "%s") { fields { name '
            'type { name kind '
            '  ofType { name kind '
            '    ofType { name kind '
            '      ofType { name kind ofType { name } } } } } } } }' % name)
    t = (d.get("data") or {}).get("__type")
    if not t:
        return None
    return [(f["name"], typename(f["type"])) for f in t["fields"]]

def find_day_field(fields):
    for n, tn in fields or []:
        if tn and "day" in tn.lower():
            return n, tn
    return None, None

def find_count(fields):
    """Champ entier direct, ou connection avec un compteur."""
    for n, tn in fields or []:
        if tn in ("Int", "Float"):
            return n
    for n, tn in fields or []:
        if tn and "Connection" in tn:
            cf = type_fields(tn)
            for cn, ctn in cf or []:
                if ctn in ("Int", "Float") and "count" in cn.lower():
                    return f"{n}{{{cn}}}"
    return None

# ---------- 1. liste des types *contribution* ----------
section("Types du schéma contenant 'contribution'")
d = gql("query { __schema { types { name } } }")
if "data" in d:
    names = [t["name"] for t in d["data"]["__schema"]["types"]]
    add("  " + ", ".join(sorted(n for n in names if "ontribution" in n)))
else:
    add("  " + json.dumps(d)[:300])

# ---------- 2. structure du calendrier ----------
cal_fs  = type_fields("ContributionCalendar")
week_fs = type_fields("ContributionCalendarWeek")
add("")
section("ContributionCalendar fields")
add("  " + str(cal_fs))
section("ContributionCalendarWeek fields")
add("  " + str(week_fs))

# ---------- 3. où sont les jours ? ----------
via_weeks = bool(week_fs)
if via_weeks:
    day_field, day_type = find_day_field(week_fs)
else:
    day_field, day_type = find_day_field(cal_fs)
# secours : si la résolution de type a échoué, forcer le type connu
if day_field and not day_type:
    day_type = "ContributionCalendarDay"

section(f"Jour : champ={day_field!r} type={day_type!r} (via_weeks={via_weeks})")
day_fs = type_fields(day_type) if day_type else None
add("  champs du jour : " + str(day_fs))

count_expr = find_count(day_fs)
add(f"  compteur : {count_expr!r}")

# ---------- 4. test de la requête reconstituée ----------
if day_field and count_expr:
    if via_weeks:
        mid = "{contributionCalendar{weeks{" + day_field + "{" + count_expr + "}}}}"
    else:
        mid = "{contributionCalendar{" + day_field + "{" + count_expr + "}}"
    q = ("query($login: String!, $from: DateTime!)"
         "{user(login:$login){contributionsCollection(from:$from)" + mid + "}}}")
    section("TEST: " + q)
    d = gql(q, variables={"login": "mdeniard", "from": "2026-11-28T00:00:00Z"})
    if "data" in d and d["data"].get("user"):
        cal = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        container = cal["weeks"] if via_weeks else [cal]
        def val(day):
            if "{" in count_expr:
                outer, inner = count_expr.strip("{}").split("{")
                inner = inner.strip("}")
                return day[outer][inner]
            return day[count_expr]
        total = 0; nz = 0; nweeks = 0
        for w in container:
            days = w[day_field] if via_weeks else w[day_field]
            nweeks += 1
            for x in days:
                v = val(x)
                total += v
                nz += 1 if v else 0
        add(f"  OK — {nweeks} semaines, {total} contributions sur 30 j, {nz} jours actifs")
        add("  => REQUETE FONCTIONNELLE :")
        add("     " + q)
    else:
        add("  ECHEC: " + json.dumps(d, ensure_ascii=False)[:500])
else:
    add("\n  (champ jour ou compteur non trouvé — voir les listes ci-dessus)")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")
print("\n".join(out))
