#!/usr/bin/env python3
"""Unit tests for github-pages-seo-skill v0.3 (20 checks, zero-arg CLI, broken links, subpath asset 404s, framework detection)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
CLI_SCRIPT = SCRIPTS_DIR / "gh_pages_seo.py"

sys.path.insert(0, str(SCRIPTS_DIR))
from audit_gh_pages_seo import rel_path_to_url_path, run_audit
from fix_gh_pages_seo import fix_robots_txt, generate_sitemap

LONG_BODY = " ".join(["GitHub Pages static site SEO optimization and Google Search Console indexing checklist."] * 18)


class TestGitHubPagesSEOSkillV3(unittest.TestCase):
    def test_multi_sitemap_and_reserved_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            robots = root / "robots.txt"
            base = "https://example.org"
            news = "User-agent: CustomBot\nDisallow: /private/\nSitemap: https://example.org/news.xml\n"
            main = "sitemap: https://example.org/sitemap.xml # main\n"
            for original in (news + main, news):
                robots.write_text(original, encoding="utf-8")
                fix_robots_txt(root, base, False)
                updated = robots.read_text(encoding="utf-8")
                self.assertTrue(updated.startswith(original))
                self.assertEqual(updated.count(base + "/sitemap.xml"), 1)
                self.assertFalse(fix_robots_txt(root, base, False)["changed"])

    def test_project_urls_round_trip(self) -> None:
        paths = {
            "buy #1.html": "/buy%20%231.html",
            "a%20b.html": "/a%2520b.html",
            "中文/index.html": "/%E4%B8%AD%E6%96%87/",
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = "https://example.org/repo/"
            for name, url in paths.items():
                file = root / name
                file.parent.mkdir(exist_ok=True)
                file.write_text("<h1>Page</h1>", encoding="utf-8")
                self.assertEqual(rel_path_to_url_path(name), url)
            self.assertEqual(rel_path_to_url_path("why?.html"), "/why%3F.html")
            links = "".join(f'<a href="/repo{url}">Read</a>' for url in paths.values())
            links = links.replace(paths["中文/index.html"], "/中文/index.html")
            links = links.replace("/buy%20", "/buy ")
            (root / "index.html").write_text(links, encoding="utf-8")
            generate_sitemap(root, base, False)
            xml = ET.parse(root / "sitemap.xml")
            self.assertEqual(
                {loc.text for loc in xml.findall(".//{*}loc")},
                {base + url.lstrip("/") for url in ["/", *paths.values()]},
            )
            checks = {c["id"]: c["status"] for c in run_audit(root, base)["checks"]}
            self.assertEqual(checks["SITEMAP_COVERAGE"], "PASS")
            self.assertEqual(checks["BROKEN_INTERNAL_LINKS"], "PASS")
            self.assertEqual(checks["INTERNAL_LINK_ORPHANS"], "PASS")
            links = links.replace("/中文/index.html", paths["中文/index.html"].lower())
            (root / "index.html").write_text(links, encoding="utf-8")
            checks = {c["id"]: c["status"] for c in run_audit(root, base)["checks"]}
            self.assertEqual(checks["INTERNAL_LINK_ORPHANS"], "PASS")

    def _create_broken_custom_domain_site(self, root: Path) -> None:
        (root / "CNAME").write_text("example.com\n", encoding="utf-8")
        (root / "_assets").mkdir()
        (root / "_assets" / "app.css").write_text("body {}", encoding="utf-8")

        (root / "index.html").write_text(
            f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Example GitHub Pages Site</title>
  <meta name="description" content="A fast static site hosted on GitHub Pages with clean SEO.">
  <meta property="og:title" content="Example GitHub Pages Site">
  <meta property="og:description" content="A fast static site hosted on GitHub Pages.">
  <link rel="stylesheet" href="/_assets/app.css">
  <script type="application/ld+json">{{"@context": "https://schema.org", "@type": "WebSite", "name": "Example"}}</script>
</head>
<body>
  <h1>Example GitHub Pages Site</h1>
  <p>{LONG_BODY}</p>
  <a href="/guide/">Read Guide</a>
</body>
</html>
""",
            encoding="utf-8",
        )

        guide_dir = root / "guide"
        guide_dir.mkdir()
        (guide_dir / "index.html").write_text(
            f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>SEO Setup Guide</title>
  <meta name="description" content="Complete setup guide for GitHub Pages SEO and Search Console.">
  <meta property="og:title" content="SEO Setup Guide">
  <meta property="og:description" content="Complete setup guide for GitHub Pages SEO.">
  <link rel="canonical" href="https://olduser.github.io/repo/guide/">
</head>
<body>
  <h1>SEO Setup Guide</h1>
  <p>{LONG_BODY}</p>
  <a href="/">Home</a>
</body>
</html>
""",
            encoding="utf-8",
        )

        (root / "404.html").write_text(
            """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Not Found</title>
  <meta name="robots" content="noindex">
</head>
<body><h1>404 Not Found</h1></body>
</html>
""",
            encoding="utf-8",
        )

    def _run_cli_json(self, args: list[str], cwd: Path | None = None) -> dict:
        proc = subprocess.run(
            [sys.executable, str(CLI_SCRIPT), *args, "--json"],
            cwd=str(cwd) if cwd else None,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"CLI failed: {proc.stderr}\n{proc.stdout}")
        return json.loads(proc.stdout)

    def test_zero_arg_auto_detect_and_one_command_fix_to_100(self) -> None:
        """Zero-argument run inside repo root auto-detects docs/ and fixes to 100/100."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            docs = repo / "docs"
            docs.mkdir()
            self._create_broken_custom_domain_site(docs)

            before = self._run_cli_json([], cwd=repo)
            self.assertEqual(Path(before["site_root"]).resolve(), docs.resolve())
            self.assertEqual(before["base_url"], "https://example.com")
            self.assertEqual(before["summary"]["fail"], 5)

            # Dry-run writes nothing
            dry = self._run_cli_json(["--fix", "--dry-run"], cwd=repo)
            self.assertTrue(dry["dry_run"])
            self.assertFalse((docs / "sitemap.xml").exists())

            # Real one-command fix
            fixed = self._run_cli_json(
                ["--fix", "--gsc-token", "gsc-xyz", "--redirect", "old.html=https://example.com/guide/"],
                cwd=repo,
            )
            self.assertEqual(fixed["after_score"], 100, json.dumps(fixed["after"], indent=2))
            self.assertEqual(fixed["after"]["summary"]["fail"], 0)
            self.assertEqual(fixed["after"]["summary"]["warn"], 0)

    def test_broken_links_subpath_assets_and_vite_framework_detection(self) -> None:
        """Detect broken internal links, root-absolute /assets/ 404s under /repo/, and Vite framework persistence."""
        base_url = "https://waterdolphinkiller.github.io/my-vite-app"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "vite.config.ts").write_text("export default {}", encoding="utf-8")
            dist = repo / "dist"
            dist.mkdir()
            (dist / "assets").mkdir()
            (dist / "assets" / "app.js").write_text("console.log(1);", encoding="utf-8")

            (dist / "index.html").write_text(
                f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>My Vite App</title>
  <meta name="description" content="Vite static site deployed to GitHub Pages subpath.">
  <script src="/assets/app.js"></script>
</head>
<body>
  <h1>My Vite App</h1>
  <p>{LONG_BODY}</p>
  <a href="/my-vite-app/does-not-exist/">Broken Link</a>
</body>
</html>
""",
                encoding="utf-8",
            )

            report = self._run_cli_json(["--base-url", base_url], cwd=repo)
            self.assertEqual(report["framework"], "vite")
            self.assertIn("postbuild", report["persistence_hint"])
            checks = {c["id"]: c for c in report["checks"]}
            self.assertEqual(checks["BROKEN_INTERNAL_LINKS"]["status"], "FAIL")
            self.assertEqual(checks["SUBPATH_ASSET_PATHS"]["status"], "FAIL")
            self.assertTrue(any("missing '/my-vite-app'" in f for f in checks["SUBPATH_ASSET_PATHS"]["affected_files"]))

    def test_thin_content_empty_js_shell_and_orphan_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "index.html").write_text(
                """<!DOCTYPE html>
<html><head><title>SPA Shell</title></head>
<body><div id="root"></div><script>console.log("app")</script></body></html>""",
                encoding="utf-8",
            )
            orphan_dir = root / "secret-page"
            orphan_dir.mkdir()
            (orphan_dir / "index.html").write_text(
                f"<!DOCTYPE html><html><head><title>Orphan</title></head><body><h1>Orphan</h1><p>{LONG_BODY}</p></body></html>",
                encoding="utf-8",
            )

            report = self._run_cli_json(["--root", str(root), "--base-url", "https://example.com"])
            checks = {c["id"]: c for c in report["checks"]}
            self.assertEqual(checks["THIN_CONTENT_CHECK"]["status"], "FAIL")
            self.assertEqual(checks["INTERNAL_LINK_ORPHANS"]["status"], "WARN")

    def test_fail_under_exit_code_on_blockers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_broken_custom_domain_site(root)
            (root / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(CLI_SCRIPT), "--root", str(root), "--fail-under", "90"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1)

    def test_showcase_docs_site_self_audit_zero_blockers(self) -> None:
        docs_dir = REPO_ROOT / "docs"
        report = self._run_cli_json(
            ["--root", str(docs_dir), "--base-url", "https://waterdolphinkiller.github.io/github-pages-seo-skill"]
        )
        self.assertGreaterEqual(report["score"], 95)
        self.assertEqual(report["summary"]["fail"], 0)


if __name__ == "__main__":
    unittest.main()
