"""Regression checks for the generated bilingual portfolio and its privacy contract."""
from pathlib import Path
import json
import shutil
import tempfile
import unittest

import render_cases
import verify

REPO = Path(__file__).resolve().parents[1]


class PortfolioContractTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.fixture = Path(self.directory.name)
        for name in ("index.html", "en.html", "case-studies.json", "projects.json", "script.js", "style.css", "robots.txt", "sitemap.xml"):
            shutil.copy2(REPO / name, self.fixture / name)
        shutil.copytree(REPO / "screens", self.fixture / "screens")
        old = verify.ROOT
        verify.ROOT = self.fixture
        self.addCleanup(setattr, verify, "ROOT", old)

    def edit(self, name, function):
        path = self.fixture / name
        path.write_text(function(path.read_text(encoding="utf-8")), encoding="utf-8")

    def mutate_case(self, cid, fn):
        path = self.fixture / "case-studies.json"
        cases = json.loads(path.read_text(encoding="utf-8"))
        fn(next(c for c in cases if c["id"] == cid))
        path.write_text(json.dumps(cases, ensure_ascii=False, indent=2), encoding="utf-8")
        render_cases.run(self.fixture)

    def reject(self):
        with self.assertRaises((AssertionError, FileNotFoundError)):
            verify.verify()

    def test_actual_twenty_case_fixture(self):
        verify.verify()

    def test_reordered_cases_rejected_even_if_regenerated(self):
        path = self.fixture / "case-studies.json"
        cases = json.loads(path.read_text())
        cases[0], cases[1] = cases[1], cases[0]
        path.write_text(json.dumps(cases))
        render_cases.run(self.fixture)
        self.reject()

    def test_missing_legacy_case_rejected(self):
        path = self.fixture / "case-studies.json"
        cases = json.loads(path.read_text())
        path.write_text(json.dumps([c for c in cases if c["id"] != "sola-scriptura"]))
        render_cases.run(self.fixture)
        self.reject()

    def test_missing_english_field_rejected_even_if_regenerated(self):
        self.mutate_case("repolens", lambda c: c["en"].update(problem=""))
        self.reject()

    def test_missing_architecture_step_rejected(self):
        self.mutate_case("orcaflow", lambda c: c["en"]["architecture"].pop())
        self.reject()

    def test_evidence_parity_rejected(self):
        self.mutate_case("cleartrace", lambda c: c["en"]["evidence"].pop())
        self.reject()

    def test_missing_new_fragment_rejected(self):
        self.edit("index.html", lambda s: s.replace('id="comentamed"', 'id="other-id"'))
        self.reject()

    def test_nonuniform_card_heading_rejected(self):
        self.edit("en.html", lambda s: s.replace("<h4>Problem</h4>", "<h4>Different layout</h4>", 1))
        self.reject()

    def test_manual_page_drift_rejected(self):
        self.edit("index.html", lambda s: s.replace("Complexidade", "Complexidade editorial", 1).replace("complexidade técnica demonstrada", "prioridade por tema"))
        self.reject()

    def test_legacy_alias_rejected_when_missing(self):
        self.edit("en.html", lambda s: s.replace('id="outros-projetos"', 'id="unused-index"'))
        self.reject()

    def test_broken_index_fragment_rejected(self):
        self.edit("index.html", lambda s: s.replace('href="#aegis"', 'href="#missing"'))
        self.reject()

    def test_private_repo_link_rejected_even_if_regenerated(self):
        self.mutate_case("mapd-casos", lambda c: c["links"].append({"url":verify.GH+"mapdcasos","pt":"Código","en":"Code"}))
        self.reject()

    def test_private_demo_link_rejected(self):
        self.mutate_case("niskier-ai-hub", lambda c: c["links"].append({"url":"https://example.invalid/private","pt":"Demo","en":"Demo"}))
        self.reject()

    def test_buried_operational_url_rejected(self):
        self.mutate_case("consultamed", lambda c: c["pt"].update(solution="Veja https://example.invalid/operational"))
        self.reject()

    def test_missing_approved_public_link_rejected(self):
        self.mutate_case("serviceflow", lambda c: c["links"].pop())
        self.reject()

    def test_orcaflow_code_link_rejected(self):
        self.mutate_case("orcaflow", lambda c: c["links"].append({"url":"https://example.invalid/code","pt":"Código","en":"Code"}))
        self.reject()

    def test_executable_link_rejected(self):
        self.mutate_case("aegis", lambda c: c["links"].append({"url":"https://example.invalid/aegis.exe","pt":"Arquivo","en":"File"}))
        self.reject()

    def test_aegis_no_windows_validation_rejected_when_removed(self):
        self.mutate_case("aegis", lambda c: c["en"].update(limits=c["en"]["limits"].replace("Never executed on Windows","Validated on Windows")))
        self.reject()

    def test_comentamed_nonclinical_limit_rejected_when_removed(self):
        self.mutate_case("comentamed", lambda c: c["pt"].update(limits=c["pt"]["limits"].replace("não substitui parecer médico","orienta a prática médica")))
        self.reject()

    def test_gorelay_production_limit_rejected_when_removed(self):
        self.mutate_case("gorelay", lambda c: c["en"].update(limits=c["en"]["limits"].replace("not a production service","ready for production")))
        self.reject()

    def test_repolens_lexical_limitation_rejected_when_removed(self):
        self.mutate_case("repolens", lambda c: c["pt"].update(limits=c["pt"]["limits"].replace("HashingEmbedder lexical","embeddings semânticos")))
        self.reject()

    def test_escalas_admin_validation_disclaimer_required(self):
        self.mutate_case("escalas-medicina", lambda c: c["en"].update(limits=c["en"]["limits"].replace("has not yet been confirmed","is fully validated")))
        self.reject()

    def test_wrong_aulapulse_url_rejected(self):
        self.mutate_case("aulapulse", lambda c: c["links"][0].update(url="https://example.invalid/"))
        self.reject()

    def test_gallery_manifest_mismatch_rejected(self):
        self.edit("script.js", lambda s: s.replace("orcaflow-budget.webp", "missing-screen.webp"))
        self.reject()

    def test_gorelay_missing_existing_screenshot_rejected(self):
        (self.fixture / "screens/gorelay-dashboard.webp").unlink()
        self.reject()

    def test_screenshot_above_budget_rejected(self):
        p = self.fixture / "screens/orcaflow-landing.webp"
        p.write_bytes(p.read_bytes() + b"x" * 200_000)
        self.reject()

    def test_unsafe_external_target_rejected(self):
        self.edit("index.html", lambda s: s.replace('target="_blank" rel="noopener noreferrer"', 'target="_blank"', 1))
        self.reject()

    def test_word_gluing_line_break_rejected(self):
        self.edit("index.html", lambda s: s.replace("Ideias que viram <br>", "Ideias que viram<br>"))
        self.reject()

    def test_missing_go_ats_keyword_rejected(self):
        self.edit("en.html", lambda s: s.replace("Go (Golang), ", ""))
        self.reject()

    def test_decorative_arrow_contact_rejected(self):
        self.edit("index.html", lambda s: s.replace('>niskier.rodrigo@gmail.com</a>', '>niskier.rodrigo@gmail.com ↗</a>'))
        self.reject()

    def test_missing_social_metadata_rejected(self):
        self.edit("en.html", lambda s: s.replace('<meta name="twitter:title"', '<meta name="x-removed"'))
        self.reject()

    def test_missing_software_json_ld_rejected(self):
        self.edit("index.html", lambda s: s.replace('"@type":"SoftwareSourceCode"', '"@type":"CreativeWork"'))
        self.reject()

    def test_sitemap_missing_english_rejected(self):
        self.edit("sitemap.xml", lambda s: s.replace("<loc>https://rn-dev-portfolio-orcin.vercel.app/en.html</loc>", ""))
        self.reject()

    def test_robots_without_sitemap_rejected(self):
        self.edit("robots.txt", lambda s: s.replace("Sitemap:", "# Sitemap:"))
        self.reject()

    def test_print_header_missing_white_background_rejected(self):
        self.edit("style.css", lambda s: s.replace(".portfolio-case-header{background:#fff!important", ".portfolio-case-header{background:#111!important"))
        self.reject()


if __name__ == "__main__":
    unittest.main()
