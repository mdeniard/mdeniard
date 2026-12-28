<!--
  GitHub Profile README — Malo Deniard (@mdeniard)
  Coller ce fichier dans : https://github.com/mdeniard/mdeniard

  Identité « Continental » (ambiance John Wick) — version épurée
  · fond #0A0A0C · rouge #E63946 · or #C9A227 / #D4AF37 · texte #EDEDEF

  Les visuels (carte-titre, terminal, fil rouge, footer) sont des SVG
  inline maison : aucun service externe. La heatmap de commits
  (heatmap.svg) est générée et mise à jour chaque nuit par
  .github/workflows/heatmap.yml à partir des vraies contributions.
-->

<!-- ========== CARTE-TITRE ========== -->
<p align="center">
  <svg viewBox="0 0 1000 210" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Malo Deniard">
    <rect width="1000" height="210" fill="#0A0A0C"/>
    <line x1="60" y1="26" x2="940" y2="26" stroke="#C9A227" stroke-width="1"/>
    <line x1="60" y1="30" x2="940" y2="30" stroke="#C9A227" stroke-width="0.5" opacity="0.5"/>
    <text x="500" y="120" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="60" font-weight="bold" fill="#EDEDEF" letter-spacing="10">MALO DENIARD</text>
    <line x1="410" y1="142" x2="590" y2="142" stroke="#E63946" stroke-width="3"/>
    <text x="500" y="174" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="19" fill="#C9A227" letter-spacing="4">ÉTUDIANt EN ÉCOLE D'INGÉNIEUR · ENSAI</text>
    <line x1="60" y1="192" x2="940" y2="192" stroke="#C9A227" stroke-width="0.5" opacity="0.5"/>
  </svg>
</p>

## Qui suis-je ?

Étudiant en école d'ingénieur à l'**ENSAI** (Rennes) — à la frontière des maths, de la stat et de l'info, avec un faible pour le code fonctionnel (OCaml) et le SQL.

<!-- ========== TERMINAL ========== -->
<p align="center">
  <svg viewBox="0 0 1000 250" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Terminal">
    <rect width="1000" height="250" rx="12" fill="#0D0D0F" stroke="#26262B" stroke-width="1"/>
    <path d="M12,0 H988 A12,12 0 0 1 1000,12 V34 H0 V12 A12,12 0 0 1 12,0 Z" fill="#151519"/>
    <circle cx="26" cy="17" r="6" fill="#E63946"/>
    <circle cx="48" cy="17" r="6" fill="#C9A227"/>
    <circle cx="70" cy="17" r="6" fill="#3E7C46"/>
    <text x="500" y="22" text-anchor="middle" font-family="monospace" font-size="13" fill="#8A8F98">malo@ensai : ~</text>
    <text x="28" y="72" font-family="monospace" font-size="17"><tspan fill="#C9A227">malo@ensai:~$</tspan><tspan fill="#EDEDEF"> whoami</tspan></text>
    <text x="28" y="98" font-family="monospace" font-size="16" fill="#9AA0A8">&gt; étudiant en école d'ingénieur — ENSAI · Rennes</text>
    <text x="28" y="130" font-family="monospace" font-size="17"><tspan fill="#C9A227">malo@ensai:~$</tspan><tspan fill="#EDEDEF"> cat stack.txt</tspan></text>
    <text x="28" y="156" font-family="monospace" font-size="16" fill="#9AA0A8">&gt; python · sql · ocaml · r</text>
    <text x="28" y="188" font-family="monospace" font-size="17"><tspan fill="#C9A227">malo@ensai:~$</tspan><tspan fill="#EDEDEF"> ./motivation</tspan></text>
    <text x="28" y="214" font-family="monospace" font-size="16" fill="#9AA0A8">&gt; toujours en construction</text>
    <rect x="279" y="199" width="9" height="18" fill="#C9A227">
      <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/>
    </rect>
  </svg>
</p>

<!-- ========== FIL ROUGE (separateur animé) ========== -->
<p align="center">
  <svg viewBox="0 0 1000 120" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Fil rouge">
    <rect width="1000" height="120" fill="#0A0A0C"/>
    <path d="M0,60 C170,32 335,88 500,60 C665,32 830,88 1000,60" fill="none" stroke="#E63946" stroke-width="10" stroke-linecap="round" opacity="0.16">
      <animate attributeName="opacity" values="0.08;0.26;0.08" dur="4s" repeatCount="indefinite"/>
    </path>
    <path d="M0,60 C170,32 335,88 500,60 C665,32 830,88 1000,60" fill="none" stroke="#E63946" stroke-width="3" stroke-linecap="round"/>
    <circle r="5.5" fill="#D4AF37" stroke="#0A0A0C" stroke-width="1">
      <animateMotion dur="5s" repeatCount="indefinite" path="M0,60 C170,32 335,88 500,60 C665,32 830,88 1000,60"/>
    </circle>
  </svg>
</p>

<!-- ========== HEATMAP DE COMMITS (animée — « onde de chaleur ») ==========
     heatmap.svg est générée par .github/workflows/heatmap.py : elle récupère
     tes vraies contributions et se met à jour toutes les nuits.
     Avant le 1er run du workflow, c'est un placeholder (grille vide). -->
<p align="center">
  <img
    src="heatmap.svg"
    alt="Heatmap des contributions animée"
    width="100%"
  />
</p>

<!-- ========== FOOTER ========== -->
<p align="center">
  <svg viewBox="0 0 1000 70" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Pied de page">
    <rect width="1000" height="70" fill="#0A0A0C"/>
    <line x1="120" y1="22" x2="880" y2="22" stroke="#C9A227" stroke-width="0.5" opacity="0.4"/>
    <text x="500" y="50" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="12" fill="#8A8F98" letter-spacing="6">THE CONTINENTAL</text>
  </svg>
</p>
