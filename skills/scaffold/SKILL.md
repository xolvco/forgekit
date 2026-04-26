---
name: scaffold
description: Scaffold a runnable Streamlit + PyWebView + PyInstaller desktop app — launcher, PyInstaller spec, multi-platform release CI, MkDocs site, license attribution, Help menu, About dialog. Use when the user says they want to start a new Python desktop app, set up a new project from this stack, or build a CLI/desktop bundle for a Streamlit tool.
---

# /forgekit:scaffold

Bootstrap a Python desktop-app project on the Streamlit + PyWebView + PyInstaller stack — the same pattern behind public projects like ForgeAssembler, FunscriptForge, ForgeYT, and forgegen — without the 2-3 hours of plumbing.

## When to invoke

The user wants to:
- Start a new desktop app from this stack
- Add a desktop bundle (PyInstaller) to an existing Streamlit tool
- Replicate "the launcher pattern from my last project" without copy-pasting

If the user is already mid-project with a Streamlit app and just wants the PyInstaller spec, use the `_specs/` template only — don't overwrite their existing files.

## What this skill does

1. Gathers ten variables interactively (or accepts them as arguments).
2. Runs `${CLAUDE_SKILL_DIR}/scripts/scaffold.py` to materialize the project.
3. Prints a post-install checklist of the manual steps still to do (create the GitHub repo, create the releases repo, add `RELEASES_PAT` secret, replace placeholder icon, tag v0.0.1).

The substitution engine is in `scripts/scaffold.py` — pure Python stdlib, no Claude needed once invoked. Templates live in `templates/`.

## Variables (gather these from the user)

| Variable | Example | Notes |
| --- | --- | --- |
| `product_name` | `ForgeGen` | PascalCase product name. Used in window titles, About dialog, README headings, release notes. |
| `product_name_lower` | `forgegen` | Auto-derived from `product_name` (lowercased, no spaces). Used in launcher filename, package name, CLI binary name, env-var prefixes. |
| `repo_handle` | `liquid-releasing/forgegen` | `<org>/<repo>`. Used in Help menu URLs, release.yml dispatch targets, mkdocs `repo_url`. |
| `releases_repo_handle` | `liquid-releasing/forgegen-releases` | Auto-suggest as `{repo_handle}-releases`; let user override. Used in release.yml as the publish target. |
| `tagline` | `Generate funscripts from audio in seconds` | Single-sentence elevator pitch. Used in README, About dialog, mkdocs `site_description`. |
| `company_name` | `Liquid Releasing` | Used in LICENSE, THIRD_PARTY_LICENSES.md, About dialog, mkdocs copyright. |
| `company_domain` | `liquidreleasing` | Used in macOS bundle identifier (`com.{company_domain}.{product_name_lower}`). Lowercase, no dots. |
| `discord_invite_url` | `https://discord.gg/abc123` | Optional. Press enter to skip — Help menu and About dialog will hide the Discord entry. |
| `docs_url` | `https://liquid-releasing.github.io/forgegen/` | Auto-suggest from `repo_handle` (GitHub Pages convention). Used in About dialog, README badge, Help menu. |
| `target_dir` | `/c/Users/bruce/Projects/forgegen` | Where to write the scaffold. Must be empty or non-existent. |

If the target directory already contains files, the skill MUST stop and ask the user to confirm before overwriting. Pass `--force` to the script to override.

## How to invoke the script

Use the Bash tool. The script lives at `${CLAUDE_SKILL_DIR}/scripts/scaffold.py`:

```bash
python "${CLAUDE_SKILL_DIR}/scripts/scaffold.py" \
  --product-name "ForgeGen" \
  --product-name-lower "forgegen" \
  --repo-handle "liquid-releasing/forgegen" \
  --releases-repo-handle "liquid-releasing/forgegen-releases" \
  --tagline "Generate funscripts from audio in seconds" \
  --company-name "Liquid Releasing" \
  --company-domain "liquidreleasing" \
  --discord-invite-url "https://discord.gg/sZWCqgxY" \
  --docs-url "https://liquid-releasing.github.io/forgegen/" \
  --target-dir "/c/Users/bruce/Projects/forgegen"
```

The script exits non-zero on any error. It does NOT run `git init`; the skill should run it after the script succeeds (so a partial scaffold doesn't leave a half-init'd repo).

## Post-scaffold checklist (print this verbatim)

After the script succeeds and you've run `git init`, show the user:

```
forgekit scaffolded {product_name} at {target_dir}.

Next steps (you do these — forgekit doesn't):

  1. Create the main repo:
       gh repo create {repo_handle} --public --source={target_dir} --push

  2. Create the releases repo AND seed it with an initial commit so a default
     branch exists. (Without this, the first cross-repo release will fail with
     "Invalid target_commitish" because GitHub's release-notes API can't
     anchor against an empty repo.) Two commands:
       gh repo create {releases_repo_handle} --public --description "Release artifacts for {product_name}"
       gh api repos/{releases_repo_handle}/contents/README.md \
         --method PUT \
         -f message="Initial commit" \
         -f content="$(printf '# {product_name} — release artifacts\n\nDownload latest at: https://github.com/{releases_repo_handle}/releases/latest\n\nSource: https://github.com/{repo_handle}\n' | base64 -w0)"

  3. Add a Personal Access Token to the main repo as a secret named RELEASES_PAT
     (Settings → Secrets and variables → Actions → New repository secret).
     The PAT needs `contents:write` on the releases repo. Use a Classic PAT with
     `repo` scope if cross-org dispatch is needed.

  4. Replace the placeholder icon at media/{product_name_lower}.ico (Windows)
     and media/{product_name_lower}_icon.png (macOS/Linux source PNG, 1024×1024)
     with your real brand asset. The CI generates the macOS .icns from the PNG.

  5. Boot the scaffold:
       cd {target_dir}
       python -m venv .venv
       source .venv/bin/activate     # Windows: .venv\Scripts\activate
       pip install -r requirements.txt -r requirements-desktop.txt -r requirements-dev.txt
       python {product_name_lower}.py

     A window should appear with "Hello, {product_name}!".

  6. When ready to ship v0.0.1:
       git tag v0.0.1 -m "{product_name} v0.0.1"
       git push origin v0.0.1

     The release.yml workflow will build the three-platform bundle and publish
     it to {releases_repo_handle}.
```

## Notes for future expansion

- If/when `forgekit:release` ships, steps 1-3 above become a single skill invocation.
- If/when `forgekit:icon` ships, step 4 becomes "drop your hero PNG, run the skill."
- For now: keep the skill simple and the manual steps documented.
