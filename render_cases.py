"""Generate the same static case-study component for both portfolio languages.

The source of truth is case-studies.json. No JS or API is required for any case.
The historic screenshot/gallery registry still belongs to projects.json/script.js.
"""
from pathlib import Path
from html import escape
import argparse
import json

ROOT = Path(__file__).resolve().parent
START = "<!-- BEGIN STANDARDIZED CASE STUDIES -->"
END = "<!-- END STANDARDIZED CASE STUDIES -->"

COPY = {
    "pt": {
        "eyebrow": "PORTFÓLIO DE ENGENHARIA DE SOFTWARE",
        "title": "Projetos e evidências de desenvolvimento.",
        "intro": "Os cases seguem uma estrutura única e ordem editorial que combina complexidade técnica demonstrada e relevância para vagas de Análise e Desenvolvimento de Sistemas (ADS).",
        "notice": "São projetos pessoais ou aplicados, não vinte contratos profissionais. Demais dados, contextos de teste e limites são declarados em cada case. Código e ambiente privados não têm links operacionais.",
        "nav": "Índice de todos os projetos",
        "problem": "Problema", "solution": "Solução", "architecture": "Arquitetura e fluxo",
        "stack": "Stack", "evidence": "Evidências técnicas", "limits": "Escopo e limites",
        "links": "Links de evidência", "nolink": "Sem link público de código ou ambiente.",
        "capture": "Captura de tela existente", "gallery": "Ver mais telas", "open": "Ver telas de",
    },
    "en": {
        "eyebrow": "SOFTWARE ENGINEERING PORTFOLIO",
        "title": "Projects and development evidence.",
        "intro": "All case studies use one structure and an editorial order combining demonstrated technical complexity and relevance to junior software development roles.",
        "notice": "These are personal or applied projects, not twenty professional contracts. Data, test settings and limitations are specified in each case. Private source and environments have no operational links.",
        "nav": "Index of all projects",
        "problem": "Problem", "solution": "Solution", "architecture": "Architecture and flow",
        "stack": "Stack", "evidence": "Technical evidence", "limits": "Scope and limitations",
        "links": "Evidence links", "nolink": "No public source or environment link.",
        "capture": "Existing screenshot", "gallery": "View more screens", "open": "View screens of",
    },
}


def load_cases(root=ROOT):
    return json.loads((root / "case-studies.json").read_text(encoding="utf-8"))


def e(value):
    return escape(str(value), quote=True)


def render_case(case, lang, number):
    t = COPY[lang]
    c = case[lang]
    cid, name = e(case["id"]), e(case["name"])
    flow = "\n".join(
        f'                <li><strong>{e(title)}</strong><span>{e(detail)}</span></li>'
        for title, detail in c["architecture"]
    )
    tags = "".join(f'<li>{e(tag)}</li>' for tag in case["stack"])
    evidence = "\n".join(f'                <li>{e(item)}</li>' for item in c["evidence"])
    links = "\n".join(
        f'                <a class="portfolio-evidence-link" href="{e(item["url"])}" target="_blank" rel="noopener noreferrer">{e(item[lang])} <span aria-hidden="true">↗</span></a>'
        for item in case["links"]
    )
    if not links:
        links = f'                <p class="portfolio-link-note">{e(t["nolink"])}</p>'

    figure = ""
    s = case.get("shot")
    if s:
        action = ""
        if s.get("gallery"):
            action = (
                f'                <button class="text-link open-gallery" data-project="{e(s["gallery"])}" '
                f'aria-label="{e(t["open"]+" "+case["name"])}">{e(t["gallery"])}</button>\n'
            )
        figure = f"""          <figure class="portfolio-shot">
            <img src="screens/{e(s["filename"])}" width="{s['width']}" height="{s['height']}" alt="{e(s[lang]["alt"])}" loading="lazy" decoding="async">
            <figcaption><strong>{e(t["capture"])}:</strong> {e(s[lang]["caption"])}
{action}            </figcaption>
          </figure>
"""
    return f"""      <article class="portfolio-case" id="{cid}" aria-labelledby="{cid}-title">
        <header class="portfolio-case-header">
          <div class="portfolio-case-meta"><span class="portfolio-case-number">{number:02d}</span><span>{e(c["domain"])}</span><span class="portfolio-case-status">{e(c["status"])}</span></div>
          <h3 id="{cid}-title">{name}</h3>
          <p class="portfolio-case-summary">{e(c["summary"])}</p>
        </header>
        <div class="portfolio-case-grid">
          <div class="portfolio-case-main">
            <section class="portfolio-field"><h4>{e(t["problem"])}</h4><p>{e(c["problem"])}</p></section>
            <section class="portfolio-field"><h4>{e(t["solution"])}</h4><p>{e(c["solution"])}</p></section>
            <section class="portfolio-field"><h4>{e(t["stack"])}</h4><ul class="portfolio-stack">{tags}</ul></section>
          </div>
          <div class="portfolio-architecture">
            <section class="portfolio-field"><h4>{e(t["architecture"])}</h4>
              <ol class="portfolio-flow">
{flow}
              </ol>
            </section>
          </div>
        </div>
        <div class="portfolio-case-evidence">
          <section class="portfolio-field"><h4>{e(t["evidence"])}</h4>
            <ul class="portfolio-evidence">
{evidence}
            </ul>
          </section>
{figure}        </div>
        <section class="portfolio-field portfolio-limits"><h4>{e(t["limits"])}</h4><p>{e(c["limits"])}</p></section>
        <section class="portfolio-field portfolio-link-field"><h4>{e(t["links"])}</h4>
          <div class="portfolio-case-links">
{links}
          </div>
        </section>
      </article>
"""


def render(cases, lang):
    t = COPY[lang]
    nav = "\n".join(
        f'            <a href="#{e(case["id"])}"><span aria-hidden="true">{number:02d}</span>{e(case["name"])}</a>'
        for number, case in enumerate(cases, 1)
    )
    cards = "".join(render_case(case, lang, num) for num, case in enumerate(cases, 1))
    return f"""{START}
    <section class="selected section" id="projetos">
      <div class="portfolio-overview">
        <span class="eyebrow">{e(t["eyebrow"])}</span>
        <h2>{e(t["title"])}</h2>
        <p>{e(t["intro"])}</p>
        <p class="portfolio-overview-note">{e(t["notice"])}</p>
        <nav class="portfolio-index" id="outros-projetos" aria-label="{e(t["nav"])}">
{nav}
        </nav>
      </div>
{cards}    </section>
    {END}"""


def replace_region(source, content):
    assert source.count(START) == source.count(END) == 1, "Case generation markers are missing"
    a, b = source.index(START), source.index(END) + len(END)
    return source[:a] + content + source[b:]


def run(root=ROOT, check=False):
    cases = load_cases(root)
    for lang, filename in (("pt", "index.html"), ("en", "en.html")):
        path = root / filename
        source = path.read_text(encoding="utf-8")
        generated = replace_region(source, render(cases, lang))
        if check:
            assert generated == source, f"{filename} differs from case-studies.json/renderer"
        else:
            path.write_text(generated, encoding="utf-8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    run(check=cli.parse_args().check)
