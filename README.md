# Rodrigo Niskier — developer portfolio

Public bilingual portfolio for software development, applied AI, automation,
EdTech and HealthTech.

- Portuguese: https://rn-dev-portfolio-orcin.vercel.app/
- English: https://rn-dev-portfolio-orcin.vercel.app/en.html

## Structure

All 20 case studies use a single static editorial and visual component, in the same
order across both languages. Engineering complexity and relevance for junior
software development roles jointly drive the editorial order; this is not a
market rating or employment claim. GoRelay leads. The card includes summary,
problem, solution, architecture, stack, evidence, explicit limitations and
authorized links, with an optional existing screenshot.

The existing five demo galleries and GoRelay screenshot remain intact (13 WebP
assets total). Public links are only for code repositories still publicly visible
or previously documented public demonstrations. Private applications, operational
endpoints, credentials and personal data are not published through this update.

- [Editorial selection, evidence and maintenance](docs/portfolio-case-standard.md)
- [Bilingual case-study manifest](case-studies.json)
- [Previously documented December cases](docs/december-case-studies.md)
- [OrçaFlow technical verification](docs/orcaflow-verification.md)

## ATS and accessibility

Both pages use semantic static HTML, standard headings, text-first cases,
plain-text technical skills, education and professional profile, metadata/JSON-LD,
hreflang, print rules and self-hosted CSS. JavaScript only powers the optional
screenshot gallery; no private system must be contacted to read a case.

The renderer and verifier enforce card order, common structure, language parity,
stable case fragments, source/demo allowlists, screenshot budget and privacy.
The checks do not replace a real browser or independent project validation.

## Development and checks

```bash
python3 render_cases.py
python3 render_cases.py --check
node --check script.js
python3 verify.py
python3 -m unittest discover -s tests -v
python3 -m http.server 8000
```

Primary files: case-studies.json, render_cases.py, index.html, en.html,
style.css, projects.json, script.js, verify.py and screens/.
The manifest is the source of truth for the ordered bilingual case cards.
The committed HTML is generated and remains readable without client-side code.
The screenshot gallery retains its separate registry for compatibility.

Vercel hosts the static portfolio. This repository contains no runtime secrets.
See the individual case for documented test scope and implementation limits.
