#!/usr/bin/env python3
"""Diagnostic one-shot : introspecte le schéma GraphQL GitHub actuel
(ContributionDay / ContributionConnection) et teste les requêtes
candidates avec le token du workflow. Écrit le résultat dans DIAG_OUT.

Ce fichier est temporaire : il sera supprimé une fois le fix appliqué.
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

out = [f"DIAG — token présent: {bool(TOKEN)}, prefixe: {TOKEN[:4]!r}"]

def section(t):
    out.append(f"\n===== {t} =====")

section("ContributionDay fields")
d = gql('query { __type(name: "ContributionDay") { fields { name description } } }')
t = d.get("data", {}).get("__type")
if t:
    for f in t["fields"]:
        out.append(f"  {f['name']:25} {(f['description'] or '')[:90]}")
else:
    out.append("  " + json.dumps(d)[:400])

section("ContributionConnection fields")
d = gql('query { __type(name: "ContributionConnection") { fields { name description } } }')
t = d.get("data", {}).get("__type")
if t:
    for f in t["fields"]:
        out.append(f"  {f['name']:25} {(f['description'] or '')[:90]}")
else:
    out.append("  " + json.dumps(d)[:400])

section("TEST 1: days{date contributionCount} (l'ancienne requete)")
q = ('query($login: String!, $from: DateTime!)'
     '{user(login:$login){contributionsCollection(from:$from)'
     '{contributionCalendar{weeks{days{date contributionCount}}}}}}}')
d = gql(q, variables={"login": "mdeniard", "from": "2026-12-21T00:00:00Z"})
if "data" in d:
    weeks = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    total = sum(x["contributionCount"] for w in weeks for x in w["days"])
    out.append(f"  OK — total {total} sur 7 j")
else:
    out.append("  ECHEC: " + json.dumps(d, ensure_ascii=False)[:400])

section("TEST 2: days{date contributions{totalCount}}")
q = ('query($login: String!, $from: DateTime!)'
     '{user(login:$login){contributionsCollection(from:$from)'
     '{contributionCalendar{weeks{days{date contributions{totalCount}}}}}}}')
d = gql(q, variables={"login": "mdeniard", "from": "2026-12-21T00:00:00Z"})
if "data" in d:
    weeks = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    total = sum(x["contributions"]["totalCount"] for w in weeks for x in w["days"])
    nz = sum(1 for w in weeks for x in w["days"] if x["contributions"]["totalCount"])
    out.append(f"  OK — total {total} sur 7 j, {nz} jours actifs")
else:
    out.append("  ECHEC: " + json.dumps(d, ensure_ascii=False)[:400])

section("TEST 3: days{date contributions{totalContributions}}")
q = ('query($login: String!, $from: DateTime!)'
     '{user(login:$login){contributionsCollection(from:$from)'
     '{contributionCalendar{weeks{days{date contributions{totalContributions}}}}}}}')
d = gql(q, variables={"login": "mdeniard", "from": "2026-12-21T00:00:00Z"})
if "data" in d:
    weeks = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    total = sum(x["contributions"]["totalContributions"] for w in weeks for x in w["days"])
    out.append(f"  OK — total {total} sur 7 j")
else:
    out.append("  ECHEC: " + json.dumps(d, ensure_ascii=False)[:400])

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")
print("\n".join(out))
