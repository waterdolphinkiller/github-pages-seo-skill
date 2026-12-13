# github-pages-seo-skill

Zero-argument **GitHub Pages SEO** 20-point audit and auto-fix Agent Skill built for **GitHub Pages**, **Lovable**, **Cursor**, and **Claude Code** developers (plus Codex and Gemini CLI). Fix missing sitemaps, `.github.io` duplicate indexing, and Google Search Console exclusions in one local Python command.

### 1. Install as an AI Agent Skill (Claude Code · Cursor · Codex · Gemini CLI)

```bash
npx skills add waterdolphinkiller/github-pages-seo-skill
```

### 2. Online Showcase & Repository

- **Live Showcase & Command Builder**: https://waterdolphinkiller.github.io/github-pages-seo-skill/
- **Repository**: https://github.com/waterdolphinkiller/github-pages-seo-skill
- **License**: MIT · **Runtime**: Python 3.8+ (standard library only, Windows / macOS / Linux)

| Capability | github-pages-seo-skill (Free) | Paid SEO Suites (Ahrefs / Semrush) | Manual GitHub Pages Config |
| :--- | :--- | :--- | :--- |
| **Cost & Setup** | Free (MIT), zero dependencies | $99–$249/month SaaS | Free, slow trial-and-error |
| **GitHub Pages Auto-Fix** | 1-command `--fix` (sitemap, robots, canonicals, `.nojekyll`) | Reports only; no repo file edits | Manual XML & HTML edits |
| **`/repo/` & `.github.io` Traps** | Detects & rewrites subpath/domain leaks | Generic web crawl only | Easy to miss on rebuilds |
| **AI Agent & CI Ready** | Native `SKILL.md`, `--json`, CI exit gate | Web dashboard only | No automated regression gate |

![GitHub Pages SEO Audit Before and After](assets/before-after-terminal.svg)

## Local Python Quick Start

Run locally with zero arguments (`python` on Windows PowerShell, `python3` on macOS/Linux):

```bash
# 1. Auto-detect site folder (docs/, dist/, _site/, out/, public/, .) and audit
python scripts/gh_pages_seo.py

# 2. Preview deterministic fixes safely without modifying files
python scripts/gh_pages_seo.py --fix --dry-run

# 3. Apply fixes and verify Before -> After score
python scripts/gh_pages_seo.py --fix
```

Reproduce the `62/100 -> 100/100` demo locally in 1 second:

```bash
python scripts/run_demo.py
```

## GitHub Pages Not Indexed by Google: Fixing "Discovered" & "Crawled - currently not indexed"

When a **GitHub Pages** or **Lovable** static export is live in your browser but missing from Google, Search Console usually reports *"Discovered - currently not indexed"* or *"Crawled - currently not indexed"*. `gh_pages_seo.py` catches the four root causes deterministically:

- **Missing `.nojekyll` (`NOJEKYLL_CHECK`)**: Jekyll silently strips `_assets/`, `_next/`, and `_astro/` folders, causing Googlebot to hit 404 on CSS/JS and render a blank page.
- **Empty JS Shells (`THIN_CONTENT_CHECK`)**: Flags pages with fewer than 30 visible static words as a hard `BLOCKER` and pages under 150 words as `POLISH`.
- **Orphan Subpages (`INTERNAL_LINK_ORPHANS`)**: Builds an internal link graph to flag subpages receiving zero inbound links.
- **Broken Links & `/repo/` Asset 404s (`BROKEN_INTERNAL_LINKS`, `SUBPATH_ASSET_PATHS`)**: Catches dead `<a href>` links and root-absolute `/assets/app.js` references that 404 under `username.github.io/<repo>/`.

## GitHub Pages Google Search Console: Fixing "Duplicate without user-selected canonical"

Attaching a custom domain (`CNAME`) often leaves stale templates emitting `https://username.github.io/repo/` canonicals, splitting PageRank and triggering *"Duplicate without user-selected canonical"* in **Google Search Console**.

- Validates `CNAME` bare hostname syntax (`CNAME_CONSISTENCY`), HTTPS enforcement (`HTTPS_LINKS`), and clean trailing slashes (`TRAILING_SLASH_CONSISTENCY`).
- Automatically rewrites leaked `*.github.io` and missing `/repo/` canonical tags across all indexable HTML pages when you run `--fix`.
- Injects your **Google Search Console** HTML verification meta tag in one command:

```bash
python scripts/gh_pages_seo.py --fix --gsc-token YOUR_GSC_TOKEN
```

## GitHub Pages Sitemap, robots.txt & .nojekyll Auto-Generator

Non-Jekyll static sites (Vite, Astro, React, Next.js, Lovable exports, and plain HTML) do not ship with a **GitHub Pages sitemap**. Running `python scripts/gh_pages_seo.py --fix`:

- Generates a standards-compliant Sitemaps 0.9 `sitemap.xml` from all indexable HTML pages (automatically excluding `404.html`, `noindex` pages, redirect stubs, and `google*.html` verification files).
- Creates or updates `robots.txt` with `Allow: /` and the exact canonical `Sitemap:` URL.
- Creates `.nojekyll` whenever underscore asset directories exist, and prints framework-specific persistence hints (`vite`, `astro`, `nextjs`, `hugo`, `jekyll`) so rebuilds do not wipe your fixes.

## GitHub Pages 301 Redirect Workaround (Static Stubs + Cloudflare Edge)

GitHub Pages serves static files only and ignores `.htaccess` and `_redirects`. For moved URLs on GitHub Pages alone, generate a static redirect stub combining `noindex`, `<link rel="canonical">`, `<meta http-equiv="refresh">`, and `window.location.replace`:

```bash
python scripts/gh_pages_seo.py --redirect old-guide.html=https://yourdomain.com/guide/
```

For full server-side HTTP 301 redirects across legacy URL patterns, see `references/redirect-and-canonical-guide.md` for the free Cloudflare Redirect Rules setup.

## 20-Point Audit Matrix

| Category | Check IDs |
| :--- | :--- |
| **Crawl & Indexing** | `NOINDEX_CHECK`, `ROBOTS_TXT`, `NOJEKYLL_CHECK`, `CUSTOM_404_CHECK` |
| **Canonical & Domain** | `CNAME_CONSISTENCY`, `CANONICAL_TAGS`, `HTTPS_LINKS`, `TRAILING_SLASH_CONSISTENCY` |
| **Sitemap & GSC** | `SITEMAP_EXISTS_VALID`, `SITEMAP_COVERAGE`, `GSC_VERIFICATION` |
| **On-Page Metadata** | `TITLE_TAGS`, `META_DESCRIPTION`, `H1_STRUCTURE`, `SOCIAL_META`, `STRUCTURED_DATA` |
| **Content & Links** | `THIN_CONTENT_CHECK`, `INTERNAL_LINK_ORPHANS`, `BROKEN_INTERNAL_LINKS`, `SUBPATH_ASSET_PATHS` |

Add `--json` for compact AI-agent output, `--check-live` to probe live deployed headers and `sitemap.xml`, or `--fail-under 85` for CI gates.

## GitHub Actions CI SEO Gate

Copy `assets/deploy-pages.yml` into `.github/workflows/deploy-pages.yml` to run `gh_pages_seo.py --fail-under 80` before every GitHub Pages deployment (uses `actions/upload-pages-artifact@v4`).

## Included Guides & Tests

- `docs/` — Standalone GitHub Pages showcase & interactive CLI builder (self-audited by this skill).
- `references/gsc-indexing-troubleshooting.md` — Deep Google Search Console exclusion playbook.
- `references/redirect-and-canonical-guide.md` — Redirect workarounds and canonical normalization guide.

```bash
python -m unittest discover -s tests -v
```

## Static-Site & Vibe-Coding SEO/GEO Suite (5-Step Lifecycle)

These five local-first tools cover the complete lifecycle from source code to Google & AI search indexing:

| Step | Lifecycle Layer | Skill Repository | Live Browser Workbench | Install Single Skill |
| :--- | :--- | :--- | :--- | :--- |
| **01** | **Code & SPA Layer** (Lovable / Bolt / v0 / Vite) | [vibe-coding-seo-skill](https://github.com/waterdolphinkiller/vibe-coding-seo-skill) | [Open X-Ray Tool](https://waterdolphinkiller.github.io/vibe-coding-seo-skill/) | `npx skills add waterdolphinkiller/vibe-coding-seo-skill` |
| **02** | **Hosting Layer** (GitHub Pages / `.nojekyll` / `/repo/`) | **[github-pages-seo-skill](https://github.com/waterdolphinkiller/github-pages-seo-skill) (You are here)** | [Open CLI Builder](https://waterdolphinkiller.github.io/github-pages-seo-skill/) | `npx skills add waterdolphinkiller/github-pages-seo-skill` |
| **03** | **Schema & Canonical Layer** (JSON-LD `@graph` / `robots.txt`) | [json-ld-schema-skill](https://github.com/waterdolphinkiller/json-ld-schema-skill) | [Open CanonLD Studio](https://waterdolphinkiller.github.io/json-ld-schema-skill/) | `npx skills add waterdolphinkiller/json-ld-schema-skill` |
| **04** | **AI Discovery Layer** (`llms.txt` v2.1 / GEO / WAF) | [llms-txt-geo-skill](https://github.com/waterdolphinkiller/llms-txt-geo-skill) | [Open GEO Workbench](https://waterdolphinkiller.github.io/llms-txt-geo-skill/) | `npx skills add waterdolphinkiller/llms-txt-geo-skill` |
| **05** | **Search Console & CI Gate** (GSC `Table.csv` / BOM / `action.yml`) | [gsc-indexing-fix-skill](https://github.com/waterdolphinkiller/gsc-indexing-fix-skill) | [Open GSC Doctor](https://waterdolphinkiller.github.io/gsc-indexing-fix-skill/) | `npx skills add waterdolphinkiller/gsc-indexing-fix-skill` |

**Install All 5 Skills at Once (Hub & Claude Code Marketplace):**

```bash
npx skills add waterdolphinkiller/seo-geo-skills --all -g
```

Explore more local-first open-source developer tools by **[waterdolphinkiller](https://github.com/waterdolphinkiller)** at **[waterdolphinkiller.github.io](https://waterdolphinkiller.github.io/)**.

## License

MIT — see [LICENSE](LICENSE).
