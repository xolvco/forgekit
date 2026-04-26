# forgekit

**Scaffold a runnable Streamlit + PyWebView + PyInstaller desktop app in under a minute — Claude Code plugin.**

Every time I ship a new Python desktop app, I do the same yak-shaving: PyWebView launcher, PyInstaller spec, a multi-platform release CI workflow, a docs site, third-party license attribution, brand wiring (icon, About dialog, Help menu URLs). Two to three hours before I can write any product code.

forgekit is the answer to that — a Claude Code plugin that codifies the pattern.

```
/forgekit:scaffold
```

Answer ten questions. Get a runnable desktop app — launcher, spec, release.yml, mkdocs site, licenses, About dialog, Help menu, brand-ready stubs. Boot it with `streamlit run ui.py` (or the bundled launcher with `python <product>.py`) and start coding the product, not the plumbing.

## What you get

A new project directory containing:

- **`<product>.py`** — PyWebView launcher with a Streamlit subprocess, native Help menu (Documentation / Discord / GitHub / Bug report), Windows `.ico` handling, port hunting, About dialog
- **`<Product>.spec`** — PyInstaller spec for Windows / macOS / Linux bundles (collects Streamlit, sets icons, bundle identifier)
- **`.github/workflows/release.yml`** — three-platform CI (windows / macos / ubuntu) that builds the bundle, generates the macOS `.icns` from a 1024×1024 PNG, and publishes to a separate releases repo when you push a `v*` tag
- **`.github/workflows/docs.yml`** — auto-deploys the docs site to GitHub Pages on push
- **`mkdocs.yml`** — Material-theme docs site config (title, repo, social links, theme colors)
- **`README.md`** — top-level project readme with install / build / community sections
- **`LICENSE`** + **`THIRD_PARTY_LICENSES.md`** — MIT plus attributions for FFmpeg / Streamlit / PyWebView / PIL / NumPy / Matplotlib / requests / psutil / PyInstaller
- **`requirements*.txt`** — runtime, desktop, dev, docs (pinned versions matching a known-working stack)
- **`<product>_core/about.py`** — single-source-of-truth for `VERSION`, `APP_NAME`, `TAGLINE`, and the About-dialog markdown
- **`ui.py`** — minimal Streamlit "Hello, &lt;Product&gt;" stub so the scaffold boots immediately
- **`cli.py`** — minimal argparse stub with `--version`
- **`media/<product>.ico`** + `<product>_icon.png` — placeholder forge-anvil branding (replace with your own before tagging)
- **`.streamlit/config.toml`** — sensible defaults (headless, dark, your accent color)
- **`.gitignore`** — Python / IDE / build artifacts

## Install

In Claude Code:

```
/plugin install xolvco/forgekit
```

Or for local development:

```bash
git clone https://github.com/xolvco/forgekit
claude --plugin-dir ./forgekit
```

## Usage

```
/forgekit:scaffold
```

You'll be asked for ten things — product name, repo handle, tagline, company name, Discord invite (or blank), GitHub Pages URL, target directory, and a couple of cosmetic defaults you can press enter through. forgekit writes the files, runs `git init`, and prints a checklist of the manual steps still to do (create the matching releases repo, add a `RELEASES_PAT` secret, swap the placeholder icon for your real brand asset, tag `v0.0.1` to cut the first release).

## What forgekit does *not* do

- It doesn't write your product code. The `ui.py` and `cli.py` it generates are stubs — the point is you can boot them, see the desktop window appear, and *then* start coding.
- It doesn't create your GitHub repo or the matching releases repo. Those are two `gh repo create` calls; forgekit prints them for you.
- It doesn't generate a brand icon. Drop your own 1024×1024 PNG into `media/` before tagging your first release; the CI auto-generates the `.icns` for macOS.

A future `/forgekit:release` skill will automate the releases-repo + PAT + first-tag dance. A `/forgekit:icon` skill may eventually generate the platform icon set from a single hero PNG. Not in v0.0.1.

## Why a plugin?

Skills are reusable, versioned, distributable playbooks. A prompt is a thing you wrote once and forgot. A skill is a tool — installable, shareable, improvable. forgekit is a small example of the bigger idea: **codify the patterns you do over and over, ship them as plugins, stop re-deriving them**.

## License

MIT — see [LICENSE](LICENSE).
