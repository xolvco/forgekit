# forgekit

**Scaffold a runnable Streamlit + PyWebView + PyInstaller desktop app in under a minute — Claude Code plugin.**

Every time I ship a new Python desktop app, I do the same yak-shaving: PyWebView launcher, PyInstaller spec, a multi-platform release CI workflow, a docs site, third-party license attribution, brand wiring (icon, About dialog, Help menu URLs). Two to three hours before I can write any product code.

forgekit is the answer to that — a Claude Code plugin that codifies the pattern. One skill, `/forgekit:scaffold`. Answer ten questions, get a runnable desktop app + a three-platform release pipeline ready to publish to GitHub.

---

## What is this, exactly?

**forgekit is a Claude Code *plugin*.** That means three things if you're new to this:

1. **Claude Code is Anthropic's coding agent** — a CLI/IDE/web tool you talk to like a teammate. If you don't have it yet, get it: <https://claude.com/code>. It's a one-line install on macOS / Windows / Linux.

2. **A *skill* is a reusable playbook** that ships inside a Claude Code plugin. You install the plugin once, then you can invoke a skill from any project by typing `/<plugin>:<skill>`. The skill knows what to ask you and what to do with the answers. Think of it as "a prompt that's been productized — versioned, namespaced, distributed, callable."

3. **forgekit ships one skill: `/forgekit:scaffold`.** It generates a complete starting point for a Python desktop app on the Streamlit + PyWebView + PyInstaller stack. v0.0.1 is the only skill — future versions may add `/forgekit:release` and `/forgekit:icon`.

You can read the [Claude Code plugin docs](https://code.claude.com/docs/en/plugins.md) if you want the deeper picture, but you don't need to. The Quickstart below works without that context.

---

## Prerequisites

| You need | How to check |
| --- | --- |
| Claude Code installed | Run `claude --version` in any terminal |
| Python 3.11+ | `python --version` |
| Git | `git --version` |
| GitHub CLI (`gh`) | `gh --version` — only needed if you want to publish releases |
| A GitHub account | And `gh auth login` if you haven't already |

If you're missing `gh`, install from <https://cli.github.com>. If you're missing the others, your favorite package manager has them.

---

## Quickstart

End-to-end: from "I have an idea for a desktop app" to "the v0.0.1 bundle is publishing on GitHub Releases" in under thirty minutes. Most of that is waiting on CI.

### 1. Install the plugin in Claude Code

Open Claude Code (in your terminal: `claude`, or in your IDE plugin). At the prompt, type:

```text
/plugin install xolvco/forgekit
```

You'll see a confirmation that the plugin is now installed. The skill `/forgekit:scaffold` is now in your slash menu.

> **Local development?** If you want to hack on forgekit itself: `git clone https://github.com/xolvco/forgekit && claude --plugin-dir ./forgekit`.

### 2. Run the skill

In Claude Code, type:

```text
/forgekit:scaffold
```

The skill will ask you ten questions, conversationally. You can press enter to accept the auto-suggested defaults for several of them. Here's what to expect:

| # | Question | Example answer |
| - | --- | --- |
| 1 | What's the product name? | `DemoForge` |
| 2 | Lowercase form? | (auto-suggested as `demoforge`) |
| 3 | What's the GitHub repo handle? | `xolvco/demoforge` |
| 4 | What about the releases repo? | (auto-suggested as `xolvco/demoforge-releases`) |
| 5 | One-sentence tagline? | `Audience-of-one presentations in minutes.` |
| 6 | Company / org display name? | `Xolvco` |
| 7 | Lowercase domain segment for the macOS bundle id? | `xolvco` |
| 8 | Discord invite URL? | (press enter to skip) |
| 9 | Docs site URL? | (auto-suggested from #3) |
| 10 | Where should the project go? | `c:\Users\bruce\Projects\demoforge` |

The skill writes 19 files into the target directory. You'll see a list like:

```text
forgekit: wrote 19 files to c:\Users\bruce\Projects\demoforge
  + DemoForge.spec
  + demoforge.py
  + demoforge_core/__init__.py
  + demoforge_core/about.py
  ... (15 more)
```

### 3. Initialize git and make your first commit

```bash
cd <target-directory>
git init -b main
git add .
git commit -m "Initial commit — scaffolded with xolvco/forgekit"
```

### 4. Boot the app to verify it works

Before you do anything else online, prove the scaffold runs locally:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt -r requirements-desktop.txt
python <product_name_lower>.py
```

A native desktop window should appear with "Hello, &lt;Product&gt;" inside. That's a real PyWebView window wrapping a real Streamlit page. Close it when you've seen it.

If this step works, you have a runnable desktop app. Everything below is about publishing.

### 5. Create both GitHub repos

forgekit publishes release artifacts to a *separate* repo so the source repo stays small. You need both. The releases repo MUST have at least one commit (an initial README) — without it, GitHub's release-notes API fails on the first cross-repo publish with `Invalid target_commitish`.

```bash
# Source repo (the one with your code)
gh repo create <repo_handle> --public --source=. --push

# Releases repo (the one that holds the .zip / .tar.gz artifacts)
gh repo create <releases_repo_handle> --public \
  --description "Release artifacts for <product_name>"

# Seed the releases repo with a README — this creates the default branch
gh api repos/<releases_repo_handle>/contents/README.md \
  --method PUT \
  -f message="Initial commit" \
  -f content="$(printf '# <product_name> — release artifacts\n\nDownload latest at: https://github.com/<releases_repo_handle>/releases/latest\n' | base64 -w0)"
```

### 6. Add the cross-repo Personal Access Token

The release workflow on the source repo needs a token to push artifacts to the releases repo. Create one:

- Go to <https://github.com/settings/tokens/new>
- Name: `<PRODUCT_NAME>_RELEASES`
- Expiration: 1 year is reasonable
- Scope: tick **`repo`**
- Generate and copy the token

Then store it as a secret on the source repo:

```bash
gh secret set RELEASES_PAT --repo <repo_handle>
```

Paste the token at the prompt. (No echo, no shell history.)

### 7. Replace the placeholder icon

Drop a 1024×1024 transparent PNG at `media/<product_name_lower>_icon.png`. Convert it to a multi-resolution `.ico` for Windows and place at `media/<product_name_lower>.ico`. The macOS `.icns` is auto-generated by CI from the PNG.

If you skip this step, the launcher and bundle still work — they just use platform default icons.

### 8. Tag v0.0.1 and ship

```bash
git tag v0.0.1 -m "<product_name> v0.0.1"
git push origin v0.0.1
```

The release.yml workflow builds Windows / macOS / Linux bundles in parallel (~8-12 min), then publishes them to your releases repo. Watch at `https://github.com/<repo_handle>/actions`.

Done. The v0.0.1 bundle is live at `https://github.com/<releases_repo_handle>/releases/tag/v0.0.1`.

### 9. (Optional) Enable GitHub Pages for the docs site

The `docs.yml` workflow auto-publishes a Material-theme MkDocs site to the `gh-pages` branch on every push. Enable Pages on the source repo:

```bash
gh api repos/<repo_handle>/pages \
  --method POST -F source[branch]=gh-pages -F source[path]=/
```

The docs site lives at `https://<owner>.github.io/<repo>/`.

---

## What you get

A new project directory containing 19 files:

- **`<product>.py`** — PyWebView launcher with a Streamlit subprocess, native Help menu (Documentation / Discord / GitHub / Bug report), Windows `.ico` handling, port hunting, About dialog
- **`<Product>.spec`** — PyInstaller spec for Windows / macOS / Linux bundles (collects Streamlit, sets icons, bundle identifier)
- **`.github/workflows/release.yml`** — three-platform CI that builds the bundle, generates the macOS `.icns` from a PNG, and publishes to your releases repo when you push a `v*` tag
- **`.github/workflows/docs.yml`** — auto-deploys the docs site to GitHub Pages on push
- **`mkdocs.yml`** — Material-theme docs site config
- **`README.md`** — top-level project readme with install / build / community sections
- **`LICENSE`** + **`THIRD_PARTY_LICENSES.md`** — MIT plus attributions for FFmpeg / Streamlit / PyWebView / PIL / NumPy / Matplotlib / requests / psutil / PyInstaller
- **`requirements*.txt`** — runtime, desktop, dev, docs (pinned versions matching a known-working stack)
- **`<product>_core/about.py`** — single-source-of-truth for `VERSION`, `APP_NAME`, `TAGLINE`, and the About-dialog markdown
- **`ui.py`** — minimal Streamlit "Hello, &lt;Product&gt;" stub so the scaffold boots immediately
- **`cli.py`** — minimal argparse stub with `--version`
- **`media/README.md`** — placeholder pointing at the icon files you'll drop in
- **`.streamlit/config.toml`** — sensible defaults (headless, dark, accent color)
- **`.gitignore`** — Python / IDE / build artifacts

---

## What forgekit does *not* do

- **It doesn't write your product code.** The `ui.py` and `cli.py` it generates are stubs — the point is that you can boot them, see the desktop window appear, and *then* start coding.
- **It doesn't create your GitHub repos.** Step 5 above is two `gh repo create` calls plus the README seed.
- **It doesn't generate a brand icon.** Drop your own 1024×1024 PNG before tagging your first release; CI auto-generates the macOS `.icns`.
- **It doesn't auto-discover your project's dependencies.** The PyInstaller spec assumes Streamlit + Pillow + NumPy + matplotlib + imageio-ffmpeg + requests are installed (a video-processing app's footprint). If your project doesn't use some of those, trim the `collect_all()` calls in `<Product>.spec` accordingly.

A future `/forgekit:release` skill may automate steps 5-6 (repos + PAT). A `/forgekit:icon` skill may generate the platform icon set from a single hero PNG. Not in v0.0.1.

---

## Troubleshooting

### "Invalid target_commitish parameter" when CI tries to publish

Your releases repo is empty. GitHub's release-notes API needs a default branch in the target repo. Run the seed command from Step 5 above, then re-run the failed workflow:

```bash
gh run rerun <run-id> --repo <repo_handle> --failed
```

### PyInstaller fails with "Cannot find package: matplotlib"

The default spec collects matplotlib for FA-style heatmap rendering. If your product doesn't use matplotlib, either install it (`pip install matplotlib`) or remove `collect_all("matplotlib")` and the matching `mpl_*` references from `<Product>.spec`. Same logic for `imageio-ffmpeg` (audio/video processing) and `Pillow` (image manipulation).

### Launcher opens but Streamlit never loads

Check that the launcher's `ui_script` path matches your Streamlit entrypoint. The default is `ui.py`. If your project uses `app.py` instead, edit one line in `<product>.py`:

```python
ui_script = str(_here / "app.py")  # was "ui.py"
```

### Bundled exe shows the Python interpreter icon, not yours

You haven't dropped a `media/<product_name_lower>.ico` yet. Windows pywebview routes through .NET `System.Drawing.Icon`, which insists on a real ICO file (a PNG triggers `Argument 'picture' must be a picture that can be used as an Icon`). Convert your PNG to a multi-resolution ICO and place it at the expected path.

### `/forgekit:scaffold` doesn't appear in the slash menu

Either the plugin isn't installed (run `/plugin install xolvco/forgekit`) or you're in a Claude Code build that doesn't yet support plugins. Update Claude Code: `claude --update`.

---

## Why a plugin?

Skills are reusable, versioned, distributable playbooks. A prompt is a thing you wrote once and forgot. A bash script works for you but not for the next person. A Claude Code skill is a tool — installable, shareable, improvable, namespaced (`/forgekit:scaffold`), discoverable from the slash menu, conversational on input, and deterministic underneath.

forgekit is a small example of the bigger idea: **codify the patterns you do over and over, ship them as plugins, stop re-deriving them.**

---

## License

MIT — see [LICENSE](LICENSE).
