#!/usr/bin/env python3
"""forgekit scaffold engine.

Reads templates from `../templates/` and writes a runnable Streamlit +
PyWebView + PyInstaller desktop project into `--target-dir`.

Templates use a tiny syntax:
  {{var_name}}              ← literal substitution
  {{#if var_name}}          ← conditional block; kept iff `var_name` is non-empty
    ...lines...             ← (trimmed of leading blank line on output)
  {{/if}}

Files under `templates/_verbatim/` are copied as-is.
Files ending in `.tmpl` have the `.tmpl` suffix stripped on write.
Filenames containing `__product_name_lower__` (double-underscored sentinel) get
substituted at write time, so e.g. `__product_name_lower___core/about.py.tmpl`
becomes `forgegen_core/about.py`.

Exit non-zero on any error. Caller is expected to run `git init` after success.
"""

from __future__ import annotations

import argparse
import datetime
import re
import shutil
import sys
from pathlib import Path

FILENAME_VAR_RE = re.compile(r"__(\w+?)__")
COND_RE = re.compile(
    r"\{\{#if\s+(\w+)\}\}\n?(.*?)\{\{/if\}\}\n?",
    re.DOTALL,
)
VAR_RE = re.compile(r"\{\{(\w+)\}\}")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Scaffold a Streamlit + PyWebView + PyInstaller desktop app.",
    )
    p.add_argument("--product-name", required=True,
                   help="PascalCase product name (e.g. ForgeGen).")
    p.add_argument("--product-name-lower", required=True,
                   help="Lowercase product name (e.g. forgegen).")
    p.add_argument("--repo-handle", required=True,
                   help="GitHub <org>/<repo> for the main repo.")
    p.add_argument("--releases-repo-handle", required=True,
                   help="GitHub <org>/<repo> for the releases artifact repo.")
    p.add_argument("--tagline", required=True,
                   help="Single-sentence product description.")
    p.add_argument("--company-name", required=True,
                   help="Company / org display name (e.g. Liquid Releasing).")
    p.add_argument("--company-domain", required=True,
                   help="Lowercase domain segment for macOS bundle id "
                        "(e.g. liquidreleasing).")
    p.add_argument("--discord-invite-url", default="",
                   help="Discord invite URL. Empty string omits Discord wiring.")
    p.add_argument("--docs-url", required=True,
                   help="GitHub Pages or other docs site URL "
                        "(e.g. https://liquid-releasing.github.io/forgegen/).")
    p.add_argument("--target-dir", required=True,
                   help="Where to write the scaffold. Must be empty or new.")
    p.add_argument("--year", default=str(datetime.date.today().year),
                   help="Copyright year (defaults to current year).")
    p.add_argument("--force", action="store_true",
                   help="Allow writing into a non-empty directory.")
    return p.parse_args()


def build_vars(args: argparse.Namespace) -> dict[str, str]:
    return {
        "product_name": args.product_name,
        "product_name_lower": args.product_name_lower,
        "product_name_upper": args.product_name_lower.upper(),
        "repo_handle": args.repo_handle,
        "releases_repo_handle": args.releases_repo_handle,
        "tagline": args.tagline,
        "company_name": args.company_name,
        "company_domain": args.company_domain,
        "discord_invite_url": args.discord_invite_url,
        "docs_url": args.docs_url.rstrip("/"),
        "year": args.year,
        "bundle_identifier": f"com.{args.company_domain}.{args.product_name_lower}",
    }


def render(text: str, vars: dict[str, str]) -> str:
    """Render template `text` with `vars`. Conditionals first, then variables."""

    def cond_sub(m: re.Match) -> str:
        name = m.group(1)
        body = m.group(2)
        return body if vars.get(name) else ""

    text = COND_RE.sub(cond_sub, text)

    def var_sub(m: re.Match) -> str:
        name = m.group(1)
        if name not in vars:
            raise KeyError(f"Unknown template variable: {{{{{name}}}}}")
        return vars[name]

    return VAR_RE.sub(var_sub, text)


def rewrite_filename(rel_path: Path, vars: dict[str, str]) -> Path:
    """Apply filename-level substitution and strip .tmpl.

    Filenames use `__VAR__` (double-underscore-wrapped) sentinels:
      `__product_name__.spec.tmpl`         → `ForgeGen.spec`
      `__product_name_lower___core/...`    → `forgegen_core/...`
    """
    def filename_sub(m: re.Match) -> str:
        name = m.group(1)
        # Pass through Python dunders (__init__, __main__, etc.) and
        # any other __X__ that isn't one of our declared vars.
        if name not in vars:
            return m.group(0)
        return vars[name]

    parts = []
    for part in rel_path.parts:
        part = FILENAME_VAR_RE.sub(filename_sub, part)
        if part.endswith(".tmpl"):
            part = part[: -len(".tmpl")]
        parts.append(part)
    return Path(*parts)


def is_text(path: Path) -> bool:
    """Best-effort: treat known binary extensions as binary, else text."""
    binary_exts = {".ico", ".icns", ".png", ".jpg", ".jpeg", ".gif", ".webp",
                   ".pdf", ".zip", ".tar", ".gz", ".woff", ".woff2", ".ttf"}
    return path.suffix.lower() not in binary_exts


def main() -> int:
    args = parse_args()
    target = Path(args.target_dir).resolve()

    if target.exists():
        if any(target.iterdir()) and not args.force:
            print(f"error: target {target} is not empty (use --force to override)",
                  file=sys.stderr)
            return 2
    else:
        target.mkdir(parents=True)

    vars = build_vars(args)

    here = Path(__file__).resolve().parent
    templates_root = (here.parent / "templates").resolve()
    if not templates_root.is_dir():
        print(f"error: templates dir not found at {templates_root}",
              file=sys.stderr)
        return 3

    written: list[Path] = []
    for src in sorted(templates_root.rglob("*")):
        if src.is_dir():
            continue
        rel = src.relative_to(templates_root)
        # Drop the leading `_verbatim/` segment when present.
        if rel.parts and rel.parts[0] == "_verbatim":
            rel = Path(*rel.parts[1:])
        out_rel = rewrite_filename(rel, vars)
        out_path = target / out_rel
        out_path.parent.mkdir(parents=True, exist_ok=True)

        if is_text(src):
            text = src.read_text(encoding="utf-8")
            # Only do substitution on .tmpl files; verbatim text files copy as-is.
            if src.name.endswith(".tmpl"):
                text = render(text, vars)
            out_path.write_text(text, encoding="utf-8")
        else:
            shutil.copy2(src, out_path)
        written.append(out_rel)

    print(f"forgekit: wrote {len(written)} files to {target}")
    for p in written:
        print(f"  + {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
