"""Verify static case-study pages, public links, galleries and recruiter readability."""
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import subprocess
import render_cases

ROOT = Path(__file__).resolve().parent
SITE = "https://rn-dev-portfolio-orcin.vercel.app/"
GH = "https://github.com/rodrigoniskier/"
ORDER = (
    "gorelay", "repolens", "orcaflow", "cleartrace", "niskier-ai-hub", "rn-documentai",
    "mapd-casos", "comentamed", "exposibot", "aulapulse", "atlas-decision-lab",
    "clinicaltrack", "examforge", "serviceflow", "teammural", "escalas-medicina",
    "consultamed", "aegis", "voice-ppt", "sola-scriptura",
)
GALLERY_IDS = ("orcaflow", "examforge", "clinicaltrack", "serviceflow", "teammural")
SPOTLIGHT_IMAGE = "gorelay-dashboard.webp"
ALLOWED_CASE_LINKS = {
    "gorelay": (GH + "gorelay", GH + "gorelay/tree/main/docs/adr", GH + "gorelay/blob/main/docs/benchmarks/RESULTS.md"),
    "repolens": (GH + "repolens-ai", GH + "repolens-ai/tree/v0.2.0", GH + "repolens-ai/blob/v0.2.0/docs/reports/GEMINI_RAG_EVALUATION.md"),
    "orcaflow": ("https://orcaflow-demo.vercel.app/",),
    "rn-documentai": (GH + "ai-documentos",),
    "exposibot": (GH + "appsermao",),
    # Previously published public dashboard, not a private operational endpoint.
    "aulapulse": ("https://aulapulse-google-workspace.vercel.app/",),
    "clinicaltrack": ("https://rn-clinicaltrack-demo.vercel.app", GH + "ClinicalTrack"),
    "examforge": ("https://rn-examforge-demo.vercel.app", GH + "ExamForgeAI"),
    "serviceflow": ("https://rn-serviceflow-demo.vercel.app", GH + "ServiceFlow"),
    "teammural": ("https://rn-teammural-demo.vercel.app", GH + "TeamMural"),
    "voice-ppt": (GH + "voice_ppt",),
    "sola-scriptura": (GH + "curso-teologia",),
}
PRIVATE_NAMES = ("atlas-decision-lab", "cleartrace-fintech", "aegis-windows-security",
                 "nisieraihub", "simulamed", "mapdcasos", "consultamed", "orcaflow-lab",
                 "aulapulse-google-workspace")


class PortfolioPage(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.lang = None
        self.ids = set()
        self.links = []
        self.cases = []
        self.active = None
        self.headings = []
        self.title_text = []
        self.in_field = False
        self.capture_h4 = False
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.lang = attrs.get("lang", "")
        if "id" in attrs:
            assert attrs["id"] not in self.ids, f"Duplicate ID: {attrs['id']}"
            self.ids.add(attrs["id"])
        if tag == "article" and "portfolio-case" in attrs.get("class", "").split():
            self.active = {"id": attrs.get("id"), "label": attrs.get("aria-labelledby"), "links": [], "images": [], "buttons": [], "headings": [], "text": []}
            self.cases.append(self.active)
        if tag == "a":
            self.links.append(attrs)
        if self.active is not None:
            if tag == "h4":
                self.capture_h4 = True
            if tag in ("a", "img", "button"):
                self.active[{"a": "links", "img": "images", "button": "buttons"}[tag]].append(attrs)

    def handle_endtag(self, tag):
        if tag == "h4":
            self.capture_h4 = False
        if tag == "article":
            self.active = None

    def handle_data(self, text):
        if self.active is not None:
            self.active["text"].append(text)
            if self.capture_h4 and text.strip():
                self.active["headings"].append(text.strip())


def gallery_registry():
    command = """
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync('script.js', 'utf8');
const result = vm.runInNewContext(source + '\\nJSON.stringify(projects)', {
  document:{getElementById(){return null;}}
});
process.stdout.write(result);
"""
    return json.loads(subprocess.check_output(["node", "-e", command], cwd=ROOT, text=True))


def visible_text(source):
    source = re.sub(r"(?is)<(script|style)\b.*?</\1>", "", source)
    return re.sub(r"<[^>]+>", "", source)


def verify_ats(source, filename):
    assert not re.search(r"\S<br>", source), f"<br> glues words together in {filename}"
    assert "Go (Golang)" in visible_text(source), filename
    assert re.search(r">niskier\.rodrigo@gmail\.com</a>", source), filename
    assert "↗</a>" not in source.split('id="perfil"', 1)[1].split("</section>", 1)[0], filename
    for meta in ('name="twitter:title"', 'name="twitter:description"', 'name="twitter:image"', 'property="og:image:width"', 'property="og:image:height"', 'name="robots"'):
        assert meta in source, filename
    graph = {json.loads(block)["@type"]: json.loads(block) for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', source, re.S)}
    assert {"Person", "SoftwareSourceCode"} <= set(graph), filename
    assert "Go" in graph["Person"]["knowsAbout"], filename
    assert graph["SoftwareSourceCode"]["codeRepository"] == GH + "gorelay", filename
    assert graph["SoftwareSourceCode"]["programmingLanguage"] == "Go", filename
    assert 'mailto:niskier.rodrigo@gmail.com' in source and 'rel="canonical"' in source, filename


def verify_site_files():
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    lines = [line.strip() for line in robots.splitlines()]
    assert "Allow: /" in lines and f"Sitemap: {SITE}sitemap.xml" in lines
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    for url in (SITE, SITE + "en.html"):
        assert f"<loc>{url}</loc>" in sitemap, url
    for token in ('hreflang="pt-BR"', 'hreflang="en"', 'hreflang="x-default"'):
        assert sitemap.count(token) == 2, token
    css = (ROOT / "style.css").read_text(encoding="utf-8")
    print_css = css.rsplit("@media print", 1)[-1]
    assert re.search(r"\.portfolio-case-header\{[^}]*background:#fff!important", print_css)
    assert ".portfolio-case-header *{color:#000!important" in print_css
    assert "@media(max-width:820px)" in css and "@media(max-width:480px)" in css
    assert "grid-template-columns:1fr" in css


def verify_screens(cases):
    projects = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
    gallery = gallery_registry()
    assert tuple(p["id"] for p in projects) == GALLERY_IDS
    assert tuple(p["id"] for p in gallery) == GALLERY_IDS
    by_id = {c["id"]: c for c in cases}
    images = set()
    for project, registered in zip(projects, gallery):
        assert project["name"] == registered["name"], project["id"]
        assert project["screens"] == registered["screens"], project["id"]
        assert project["screenLabels"] == registered["pt"], project["id"]
        assert len(project["screens"]) == len(registered["en"]) > 0, project["id"]
        if "screenLabelsEn" in project:
            assert project["screenLabelsEn"] == registered["en"], project["id"]
        shot = by_id[project["id"]]["shot"]
        assert shot["gallery"] == project["id"] and shot["filename"] == project["screen"] == project["screens"][0]
        assert any(x["url"] == project["demo"] for x in by_id[project["id"]]["links"])
        for name in project["screens"]:
            assert Path(name).name == name and name.endswith(".webp"), name
            images.add(name)
    assert len(images) == 12
    assert by_id["gorelay"]["shot"]["filename"] == SPOTLIGHT_IMAGE and by_id["gorelay"]["shot"]["gallery"] is None
    assert {c["id"] for c in cases if c.get("shot")} == set(GALLERY_IDS) | {"gorelay"}
    images.add(SPOTLIGHT_IMAGE)
    for name in images:
        data = (ROOT / "screens" / name).read_bytes()
        assert data[:4] == b"RIFF" and data[8:12] == b"WEBP" and len(data) < 200_000, name
    assert images == {p.name for p in (ROOT / "screens").glob("*.webp")}


def verify_limits(cases):
    mapping = {
        "gorelay": (("at-least-once", "não é um serviço de produção", "exactly-once"), ("at-least-once", "not a production service", "exactly-once")),
        "repolens": (("HashingEmbedder lexical", "não embeddings semânticos", "sem demo hospedada"), ("lexical HashingEmbedder", "not semantic embeddings", "no hosted demo")),
        "orcaflow": (("local e privado", "simulação frontend", "não são receita"), ("local and private", "frontend simulation", "not revenue")),
        "cleartrace": (("não executa pagamentos", "navegador real"), ("does not execute payments", "real-browser")),
        "atlas-decision-lab": (("não são validação preditiva", "sem demonstração pública"), ("not predictive validation", "no public demo")),
        "niskier-ai-hub": (("não qualidade", "sem endpoints divulgados"), ("not model quality", "no endpoints disclosed")),
        "comentamed": (("não afiliado ao ENAMED", "não substitui parecer médico", "sem link de acesso ou venda"), ("not affiliated with ENAMED", "does not replace medical judgment", "no access or sales link")),
        "aegis": (("nunca executado no Windows", "sem assinatura digital", "nenhum executável"), ("never executed on Windows", "unsigned", "no executable")),
        "escalas-medicina": (("ainda não foram confirmados", "dados pessoais", "sem demonstração pública"), ("has not yet been confirmed", "personal data", "no public demo")),
        "aulapulse": (("código privado", "não demonstram eficácia pedagógica"), ("private source", "do not demonstrate educational effectiveness")),
        "consultamed": (("row level security", "mantidos privados"), ("row level security", "remain private")),
        "mapd-casos": (("não substitui avaliação médica", "dados dos estudantes não são publicados"), ("does not replace medical assessment", "student data are withheld")),
        "examforge": (("simuladas", "não valida"), ("simulated", "does not validate")),
        "voice-ppt": (("arquivado",), ("archived",)),
    }
    by_id = {c["id"]: c for c in cases}
    for cid, languages in mapping.items():
        for lang, words in zip(("pt","en"), languages):
            for word in words:
                assert word.lower() in by_id[cid][lang]["limits"].lower(), f"Missing qualification: {cid}/{lang}: {word}"


def verify():
    cases = render_cases.load_cases(ROOT)
    assert tuple(c["id"] for c in cases) == ORDER, "Editorial order/inventory changed"
    for case in cases:
        assert case["name"].strip() and case["stack"] and all(x.strip() for x in case["stack"]), case["id"]
        assert tuple(x["url"] for x in case["links"]) == ALLOWED_CASE_LINKS.get(case["id"], ()), f"Unapproved or missing link: {case['id']}"
        assert len(case["pt"]["architecture"]) == len(case["en"]["architecture"]) == 4, case["id"]
        for link in case["links"]:
            assert link["pt"].strip() and link["en"].strip()
        for lang in ("pt","en"):
            row = case[lang]
            for field in ("domain","status","summary","problem","solution","limits"):
                assert isinstance(row[field], str) and row[field].strip(), f"Missing {case['id']}/{lang}/{field}"
            assert len(row["evidence"]) > 0 and all(x.strip() for x in row["evidence"]), case["id"]
            assert all(len(x) == 2 and all(y.strip() for y in x) for x in row["architecture"]), case["id"]
            assert not re.search(r"https?://", json.dumps(row)), "No buried operational URLs"
    assert tuple(len(c["pt"]["evidence"]) for c in cases) == tuple(len(c["en"]["evidence"]) for c in cases)
    verify_limits(cases)
    verify_screens(cases)
    render_cases.run(ROOT, check=True)
    for filename, lang in (("index.html","pt"), ("en.html","en")):
        source = (ROOT / filename).read_text(encoding="utf-8")
        page = PortfolioPage(source)
        assert page.lang.startswith(lang), filename
        assert tuple(x["id"] for x in page.cases) == ORDER, filename
        assert "outros-projetos" in page.ids, "Preserve legacy project-index fragment"
        index = re.search(r'<nav class="portfolio-index"[^>]*>(.*?)</nav>', source, re.S)
        assert index and tuple(re.findall(r'href="#([^"]+)"', index[1])) == ORDER, filename
        tags = render_cases.COPY[lang]
        expected = [tags[k] for k in ("problem","solution","stack","architecture","evidence","limits","links")]
        for c, parsed in zip(cases,page.cases):
            assert parsed["headings"] == expected, f"Nonuniform headings: {c['id']}/{lang}"
            assert parsed["label"] == c["id"] + "-title" and parsed["label"] in page.ids
            assert tuple(x["href"] for x in parsed["links"]) == ALLOWED_CASE_LINKS.get(c["id"], ())
            for link in parsed["links"]:
                assert link["target"] == "_blank" and {"noopener","noreferrer"} <= set(link.get("rel","").split())
            shot = c.get("shot")
            assert len(parsed["images"]) == (1 if shot else 0)
            if shot:
                img = parsed["images"][0]
                assert img["src"] == "screens/" + shot["filename"] and img["alt"] and img["loading"] == "lazy"
                assert int(img["width"]) > 0 and int(img["height"]) > 0
                buttons = parsed["buttons"]
                assert len(buttons) == (1 if shot["gallery"] else 0)
                if buttons:
                    assert buttons[0]["data-project"] == shot["gallery"] and buttons[0]["aria-label"]
        for name in PRIVATE_NAMES:
            assert GH.lower() + name not in source.lower(), f"Private repository link: {name}"
        for link in page.links:
            href = link.get("href","")
            if href.startswith("#") and href != "#":
                assert href[1:] in page.ids, f"Broken fragment: {href}"
        assert "<iframe" not in source, filename
        verify_ats(source, filename)
    verify_site_files()
    print("20 standardized bilingual case studies, editorial ordering, 20 approved links per language, 13 original screenshots/gallery, privacy, limitations, ATS and site files verified.")


if __name__ == "__main__":
    verify()
