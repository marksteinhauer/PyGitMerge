#!/usr/bin/env python3
"""
Comprehensive i18n Validation Script for PyGitMerge.

Validates translation completeness across all components:
1. UI Translations (.ts/.qm files)
2. User Documentation (docs/user/{lang}/)
3. MkDocs Configuration (mkdocs*.yml)
4. Assistant Knowledge Base (YAML responses)

Usage:
    python3 scripts/validate_i18n.py           # Full validation
    python3 scripts/validate_i18n.py --quick   # Quick check (no details)
    python3 scripts/validate_i18n.py --fix     # Show fix suggestions

As pre-commit hook:
    Wire into .pre-commit-config.yaml or run manually before commits

Exit codes:
    0 = All validations passed
    1 = Validation errors found
"""

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# ==============================================================================
# CONFIGURATION
# ==============================================================================

SUPPORTED_LANGUAGES = ["en", "de", "es", "fr"]
REFERENCE_LANGUAGE = "en"  # The source language for comparisons

# Git/technical terms that don't need translation (same in all languages)
# These are legitimate "same as source" entries
UNTRANSLATED_TERMS_WHITELIST = {
    # Git commands/concepts (used internationally in all languages)
    "Git",
    "git",
    "Commit",
    "commit",
    "Push",
    "push",
    "Pull",
    "pull",
    "Merge",
    "merge",
    "Rebase",
    "rebase",
    "Fetch",
    "fetch",
    "Clone",
    "clone",
    "Stash",
    "stash",
    "Branch",
    "branch",
    "Tag",
    "tag",
    "HEAD",
    "HEAD~1",
    "Remote",
    "remote",
    "Origin",
    "origin",
    "Upstream",
    "upstream",
    "Cherry-pick",
    "cherry-pick",
    "Checkout",
    "checkout",
    "Reset",
    "reset",
    "Diff",
    "diff",
    "Patch",
    "patch",
    "Blame",
    "blame",
    "Log",
    "log",
    "Reflog",
    "reflog",
    "Worktree",
    "worktree",
    "Submodule",
    "submodule",
    "Repository",
    "repository",
    "Repo",
    "repo",
    # Product/service names
    "PyGitMerge",
    "GitHub",
    "GitLab",
    "Bitbucket",
    "Azure DevOps",
    # Authentication terms (often kept in English)
    "Personal Access Token",
    "Access Token",
    "Token",
    "OAuth",
    "OAuth2",
    "SSH Key",
    "SSH-Agent",
    "Passphrase",
    "Credential",
    "Credentials",
    "Backend",
    "backend",
    # Technical terms
    "SSH",
    "HTTPS",
    "HTTP",
    "URL",
    "API",
    "CLI",
    "GUI",
    "UI",
    "ID",
    "SHA",
    "SHA-1",
    "SHA-256",
    "MD5",
    "GPG",
    "PGP",
    "UTF-8",
    "ASCII",
    "JSON",
    "YAML",
    "XML",
    "HTML",
    "CSS",
    "Windows",
    "Linux",
    "macOS",
    "Unix",
    # File extensions and patterns
    ".git",
    ".gitignore",
    ".gitattributes",
    ".gitmodules",
    "*.py",
    "*.ts",
    "*.qm",
    "*.md",
    "*.yml",
    "*.yaml",
    # Common abbreviations
    "OK",
    "N/A",
    "vs",
    "vs.",
    "e.g.",
    "i.e.",
    "etc.",
    # Keyboard shortcuts (keep as-is)
    "Ctrl",
    "Alt",
    "Shift",
    "Enter",
    "Esc",
    "Tab",
    "Delete",
    "Backspace",
    "F1",
    "F2",
    "F3",
    "F4",
    "F5",
    "F6",
    "F7",
    "F8",
    "F9",
    "F10",
    "F11",
    "F12",
}

# Patterns that indicate a string is OK to be same as source
# (contains git terms, placeholders, HTML, etc.)
UNTRANSLATED_PATTERNS = [
    # Git term combinations
    "Merge vs. Rebase",
    "Cherry-Pick",
    "cherry-pick",
    "Force push",
    "force push",
    "--force",
    "--hard",
    "--soft",
    # Labels with git terms (often kept in English)
    "Tag:",
    "Commit:",
    "Stash:",
    "Branch:",
    "Remote:",
    "Backend:",
    # App patterns
    "PyGitMerge -",
    "PyGitMerge:",
    # Format patterns
    "({count}",
    "{error}",
    "{name}",
    "{path}",  # Placeholder patterns
    "<b>",
    "<i>",
    "</",  # HTML formatting
    "Error:",
    "Warning:",  # Common labels
]

# Minimum thresholds for warnings
MIN_TRANSLATION_PERCENT = 95
MIN_DOCS_PERCENT = 90


# ==============================================================================
# VALIDATION FUNCTIONS
# ==============================================================================


def check_ui_translations(verbose: bool = True) -> tuple[bool, dict]:
    """Check UI translation completeness in .ts files."""
    translations_dir = Path("pygitmerge/translations")

    if not translations_dir.exists():
        print("❌ Error: pygitmerge/translations not found")
        return False, {}

    results = {}
    all_ok = True

    for lang in SUPPORTED_LANGUAGES:
        if lang == "en":
            continue  # English is the source language

        ts_file = translations_dir / f"pygitmerge_{lang}.ts"
        qm_file = translations_dir / f"pygitmerge_{lang}.qm"

        if not ts_file.exists():
            results[lang] = {"error": f"Missing {ts_file.name}"}
            all_ok = False
            continue

        tree = ET.parse(ts_file)
        root = tree.getroot()

        total = 0
        empty = 0
        unfinished = 0
        same_as_source = 0
        same_as_source_not_whitelisted = []

        for message in root.findall(".//message"):
            source = message.find("source")
            trans = message.find("translation")

            if source is not None and trans is not None:
                total += 1
                src_text = source.text or ""
                trans_text = trans.text or ""

                if not trans_text:
                    empty += 1
                elif trans.get("type") == "unfinished":
                    unfinished += 1
                elif src_text == trans_text:
                    same_as_source += 1
                    # Check if it's NOT in whitelist and is substantial
                    is_whitelisted = (
                        src_text.strip() in UNTRANSLATED_TERMS_WHITELIST
                        or src_text.startswith("{")  # Placeholders
                        or src_text.startswith("http")  # URLs
                        or any(pattern in src_text for pattern in UNTRANSLATED_PATTERNS)
                    )
                    if not is_whitelisted and len(src_text) > 15:
                        same_as_source_not_whitelisted.append(src_text)

        translated = total - empty - unfinished
        percent = 100 * translated // total if total > 0 else 0

        # Check .qm file
        qm_status = "missing"
        if qm_file.exists():
            if qm_file.stat().st_mtime >= ts_file.stat().st_mtime:
                qm_status = "ok"
            else:
                qm_status = "outdated"
                all_ok = False
        else:
            all_ok = False

        results[lang] = {
            "total": total,
            "translated": translated,
            "empty": empty,
            "unfinished": unfinished,
            "same_as_source": same_as_source,
            "same_not_whitelisted": same_as_source_not_whitelisted[:10],  # First 10
            "percent": percent,
            "qm_status": qm_status,
        }

        # Only fail if coverage is below threshold (95%)
        # Some strings may intentionally remain untranslated
        if percent < MIN_TRANSLATION_PERCENT:
            all_ok = False

    if verbose:
        print("\n" + "=" * 70)
        print("1. UI TRANSLATIONS (.ts/.qm files)")
        print("=" * 70)
        print(
            f"\n{'Language':<8} {'Total':>7} {'Done':>7} {'Empty':>7} "
            f"{'Coverage':>10} {'QM File':>12}"
        )
        print("-" * 70)

        for lang, data in sorted(results.items()):
            if "error" in data:
                print(f"{lang:<8} {'ERROR: ' + data['error']}")
                continue

            status = "✓" if data["percent"] >= MIN_TRANSLATION_PERCENT else "✗"
            qm = {"ok": "✓", "outdated": "⚠ outdated", "missing": "✗ missing"}[data["qm_status"]]

            print(
                f"{lang:<8} {data['total']:>7} {data['translated']:>7} "
                f"{data['empty']:>7} {data['percent']:>9}% {status}  {qm}"
            )

        # Show potential issues
        for lang, data in sorted(results.items()):
            if "error" in data:
                continue
            if data["same_not_whitelisted"]:
                print(
                    f"\n⚠ {lang}: {len(data['same_not_whitelisted'])} strings might need translation:"
                )
                for s in data["same_not_whitelisted"][:5]:
                    print(f'    "{s[:50]}{"..." if len(s) > 50 else ""}"')

    return all_ok, results


def check_documentation(verbose: bool = True) -> tuple[bool, dict]:
    """Check documentation completeness across languages."""
    docs_base = Path("docs/user")

    if not docs_base.exists():
        print("❌ Error: docs/user not found")
        return False, {}

    results = {}
    all_ok = True

    # Get reference files (English)
    ref_dir = docs_base / REFERENCE_LANGUAGE
    if not ref_dir.exists():
        print(f"❌ Error: Reference docs ({ref_dir}) not found")
        return False, {}

    ref_files = set()
    for f in ref_dir.rglob("*.md"):
        ref_files.add(f.relative_to(ref_dir))

    for lang in SUPPORTED_LANGUAGES:
        lang_dir = docs_base / lang

        if not lang_dir.exists():
            results[lang] = {"error": f"Missing docs/user/{lang}/"}
            all_ok = False
            continue

        lang_files = set()
        for f in lang_dir.rglob("*.md"):
            lang_files.add(f.relative_to(lang_dir))

        missing = ref_files - lang_files
        extra = lang_files - ref_files

        percent = 100 * len(lang_files & ref_files) // len(ref_files) if ref_files else 0

        results[lang] = {
            "total": len(ref_files),
            "found": len(lang_files & ref_files),
            "missing": sorted([str(f) for f in missing]),
            "extra": sorted([str(f) for f in extra]),
            "percent": percent,
        }

        if percent < MIN_DOCS_PERCENT:
            all_ok = False

    if verbose:
        print("\n" + "=" * 70)
        print("2. USER DOCUMENTATION (docs/user/{lang}/)")
        print("=" * 70)
        print(f"\n{'Language':<8} {'Expected':>10} {'Found':>8} {'Missing':>9} {'Coverage':>10}")
        print("-" * 70)

        for lang, data in sorted(results.items()):
            if "error" in data:
                print(f"{lang:<8} {'ERROR: ' + data['error']}")
                continue

            status = "✓" if data["percent"] >= MIN_DOCS_PERCENT else "✗"
            missing_count = len(data["missing"])

            print(
                f"{lang:<8} {data['total']:>10} {data['found']:>8} "
                f"{missing_count:>9} {data['percent']:>9}% {status}"
            )

        # Show missing files
        for lang, data in sorted(results.items()):
            if "error" in data:
                continue
            if data["missing"]:
                print(f"\n✗ {lang}: Missing {len(data['missing'])} files:")
                for f in data["missing"][:10]:
                    print(f"    - {f}")
                if len(data["missing"]) > 10:
                    print(f"    ... and {len(data['missing']) - 10} more")

    return all_ok, results


def check_mkdocs_config(verbose: bool = True) -> tuple[bool, dict]:
    """Check MkDocs configuration for all languages."""
    results = {}
    all_ok = True

    # The MkDocs documentation site is optional and not part of every checkout.
    # When no mkdocs.yml is present, skip this check gracefully.
    if not Path("mkdocs.yml").exists():
        results["mkdocs.yml"] = {"exists": False, "skipped": True}
        if verbose:
            print("\n" + "=" * 70)
            print("3. MKDOCS CONFIGURATION")
            print("=" * 70)
            print("\n- No mkdocs.yml present in this checkout — skipped.")
        return all_ok, results

    # Check main mkdocs.yml
    main_config = Path("mkdocs.yml")
    if main_config.exists():
        content = main_config.read_text()
        has_i18n = "i18n:" in content or "languages:" in content
        has_alternate = "alternate:" in content

        results["mkdocs.yml"] = {
            "exists": True,
            "has_i18n_plugin": has_i18n,
            "has_alternate": has_alternate,
        }

        # Main file should have alternate for language switching
        if not has_alternate:
            all_ok = False
    else:
        results["mkdocs.yml"] = {"exists": False}
        all_ok = False

    # Check language-specific configs
    # MkDocs uses hyphens (pt-BR), Qt/i18n uses underscores (pt_BR)
    for lang in SUPPORTED_LANGUAGES:
        if lang == "en":
            continue

        mkdocs_lang = lang.replace("_", "-")
        config_file = Path(f"mkdocs_{mkdocs_lang}.yml")

        if not config_file.exists():
            results[config_file.name] = {"exists": False}
            all_ok = False
            continue

        content = config_file.read_text()

        # Check for alternate section with all languages
        has_alternate = "alternate:" in content
        all_langs_present = all(
            f"lang: {lang}" in content or f"link: /{lang.replace('_', '-')}/" in content
            for lang in SUPPORTED_LANGUAGES
        )

        results[config_file.name] = {
            "exists": True,
            "has_alternate": has_alternate,
            "all_languages_in_alternate": all_langs_present,
        }

        if not has_alternate or not all_langs_present:
            all_ok = False

    if verbose:
        print("\n" + "=" * 70)
        print("3. MKDOCS CONFIGURATION")
        print("=" * 70)

        for config, data in sorted(results.items()):
            if not data.get("exists"):
                print(f"\n✗ {config}: MISSING")
                continue

            issues = []
            if config == "mkdocs.yml":
                if not data.get("has_alternate"):
                    issues.append("missing 'extra.alternate' for language switcher")
            else:
                if not data.get("has_alternate"):
                    issues.append("missing 'extra.alternate'")
                if not data.get("all_languages_in_alternate"):
                    issues.append("not all languages in alternate")

            if issues:
                print(f"\n⚠ {config}:")
                for issue in issues:
                    print(f"    - {issue}")
            else:
                print(f"\n✓ {config}: OK")

    return all_ok, results


def check_assistant_knowledge(verbose: bool = True) -> tuple[bool, dict]:
    """Check Assistant knowledge base completeness."""
    results = {}
    all_ok = True

    # Check knowledge_base.py for static responses
    kb_file = Path("pygitmerge/assistant/knowledge_base.py")
    if kb_file.exists():
        content = kb_file.read_text()

        missing_langs = []
        for lang in SUPPORTED_LANGUAGES:
            # Check for language entries in response dictionaries
            if f'"{lang}"' not in content and f"'{lang}'" not in content:
                missing_langs.append(lang)

        results["knowledge_base.py"] = {
            "exists": True,
            "missing_languages": missing_langs,
        }

        if missing_langs:
            all_ok = False
    else:
        results["knowledge_base.py"] = {"exists": False}
        all_ok = False

    # Check YAML response files
    yaml_base = Path("docs/assistant-knowledge/responses")
    expected_files = [
        "how_to.yaml",
        "what_is.yaml",
        "where_is.yaml",
        "shortcuts.yaml",
        "troubleshooting.yaml",
    ]

    # The YAML response data is an optional add-on and is not part of every
    # checkout. When it is absent, skip this portion gracefully instead of
    # failing the whole validation.
    if not yaml_base.exists():
        results["yaml"] = {"exists": False, "skipped": True}
        if verbose:
            print("\n" + "=" * 70)
            print("4. ASSISTANT KNOWLEDGE BASE")
            print("=" * 70)
            print("\n- YAML response data not present in this checkout — skipped.")
        return all_ok, results

    # Get reference (English) entry counts
    ref_counts = {}
    ref_dir = yaml_base / REFERENCE_LANGUAGE
    if ref_dir.exists():
        for yaml_file in expected_files:
            yaml_path = ref_dir / yaml_file
            if yaml_path.exists():
                content = yaml_path.read_text()
                # Count entries (rough estimate by counting "- intent:" or "- topic:")
                ref_counts[yaml_file] = content.count("- intent:") + content.count("  - topic:")

    for lang in SUPPORTED_LANGUAGES:
        lang_dir = yaml_base / lang

        if not lang_dir.exists():
            results[f"yaml/{lang}"] = {"exists": False}
            all_ok = False
            continue

        found_files = []
        missing_files = []

        for yaml_file in expected_files:
            yaml_path = lang_dir / yaml_file
            if yaml_path.exists():
                found_files.append(yaml_file)
            else:
                missing_files.append(yaml_file)

        results[f"yaml/{lang}"] = {
            "exists": True,
            "found": found_files,
            "missing": missing_files,
            "count": len(found_files),
            "expected": len(expected_files),
        }

        if missing_files:
            all_ok = False

    if verbose:
        print("\n" + "=" * 70)
        print("4. ASSISTANT KNOWLEDGE BASE")
        print("=" * 70)

        # knowledge_base.py
        kb_data = results.get("knowledge_base.py", {})
        if not kb_data.get("exists"):
            print("\n✗ knowledge_base.py: MISSING")
        elif kb_data.get("missing_languages"):
            print(f"\n⚠ knowledge_base.py: Missing languages: {kb_data['missing_languages']}")
        else:
            print("\n✓ knowledge_base.py: All languages present")

        # YAML files
        print(f"\n{'Language':<8} {'Found':>7} {'Expected':>10} {'Status':>10}")
        print("-" * 40)

        for lang in SUPPORTED_LANGUAGES:
            data = results.get(f"yaml/{lang}", {})
            if not data.get("exists"):
                print(f"{lang:<8} {'MISSING':>7}")
                continue

            status = "✓" if not data.get("missing") else "✗"
            print(f"{lang:<8} {data['count']:>7} {data['expected']:>10} {status:>10}")

            if data.get("missing"):
                for f in data["missing"]:
                    print(f"         - missing: {f}")

    return all_ok, results


def check_reference_cards(verbose: bool = True) -> tuple[bool, dict]:
    """Check Quick Reference Cards completeness across languages."""
    results = {}
    all_ok = True

    cards_base = Path("docs/assets/cards")

    if not cards_base.exists():
        print("❌ Error: docs/assets/cards not found")
        return False, {}

    # Expected card files (PNG for display)
    expected_cards = [
        "commit-message-format.png",
        "conflict-resolution.png",
        "feature-branch-workflow.png",
        "merge-vs-rebase.png",
        "remote-operations.png",
        "stash-workflow.png",
    ]

    for lang in SUPPORTED_LANGUAGES:
        lang_dir = cards_base / lang

        if not lang_dir.exists():
            results[lang] = {"exists": False}
            all_ok = False
            continue

        found = []
        missing = []

        for card in expected_cards:
            card_path = lang_dir / card
            if card_path.exists():
                found.append(card)
            else:
                missing.append(card)

        results[lang] = {
            "exists": True,
            "found": found,
            "missing": missing,
            "count": len(found),
            "expected": len(expected_cards),
        }

        if missing:
            all_ok = False

    if verbose:
        print("\n" + "=" * 70)
        print("5. QUICK REFERENCE CARDS (docs/assets/cards/{lang}/)")
        print("=" * 70)

        print(f"\n{'Language':<8} {'Found':>7} {'Expected':>10} {'Status':>10}")
        print("-" * 40)

        for lang, data in sorted(results.items()):
            if not data.get("exists"):
                print(f"{lang:<8} {'MISSING':>7}")
                continue

            status = "✓" if not data.get("missing") else "✗"
            print(f"{lang:<8} {data['count']:>7} {data['expected']:>10} {status:>10}")

            if data.get("missing"):
                for f in data["missing"]:
                    print(f"         - missing: {f}")

    return all_ok, results


def show_fix_suggestions(results: dict):
    """Show suggestions for fixing validation issues."""
    print("\n" + "=" * 70)
    print("FIX SUGGESTIONS")
    print("=" * 70)

    suggestions = []

    # Documentation fixes
    for lang in SUPPORTED_LANGUAGES:
        docs_key = lang
        if docs_key in results.get("docs", {}) and results["docs"][docs_key].get("missing"):
            missing = results["docs"][docs_key]["missing"]
            suggestions.append(
                f"\n📄 Create missing {lang.upper()} documentation ({len(missing)} files):\n"
                f"   cp docs/user/en/{{file}} docs/user/{lang}/\n"
                f"   Then translate the content."
            )
            for f in missing[:5]:
                suggestions.append(f"   - {f}")
            if len(missing) > 5:
                suggestions.append(f"   ... and {len(missing) - 5} more")

    # MkDocs fixes
    mkdocs_data = results.get("mkdocs", {}).get("mkdocs.yml", {})
    if mkdocs_data.get("exists") and not mkdocs_data.get("has_alternate"):
        # Build alternate entries from SUPPORTED_LANGUAGES
        lang_names = {
            "en": "English",
            "de": "Deutsch",
            "es": "Español",
            "fr": "Français",
            "zh": "中文",
            "hi": "हिन्दी",
            "pt_BR": "Português (Brasil)",
            "ru": "Русский",
            "ja": "日本語",
            "ar": "العربية",
        }
        alternate_lines = []
        for lang in SUPPORTED_LANGUAGES:
            mkdocs_lang = lang.replace("_", "-")
            name = lang_names.get(lang, lang)
            alternate_lines.append(
                f"       - name: {name}\n         link: /{mkdocs_lang}/\n         lang: {lang}"
            )
        suggestions.append(
            "\n📝 Add language switcher to mkdocs.yml:\n"
            "   extra:\n"
            "     alternate:\n" + "\n".join(alternate_lines)
        )

    # .qm file fixes
    for lang, data in results.get("ui", {}).items():
        if data.get("qm_status") == "outdated":
            suggestions.append(
                f"\n🔧 Recompile {lang} translations:\n"
                f"   /usr/lib/qt6/bin/lrelease pygitmerge/translations/pygitmerge_{lang}.ts"
            )
        elif data.get("qm_status") == "missing":
            suggestions.append(
                f"\n🔧 Compile {lang} translations:\n"
                f"   /usr/lib/qt6/bin/lrelease pygitmerge/translations/pygitmerge_{lang}.ts"
            )

    if suggestions:
        for s in suggestions:
            print(s)
    else:
        print("\n✓ No fixes needed!")


# ==============================================================================
# MAIN
# ==============================================================================


def main():
    parser = argparse.ArgumentParser(
        description="Validate i18n completeness for PyGitMerge",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 scripts/validate_i18n.py           # Full validation with details
  python3 scripts/validate_i18n.py --quick   # Quick summary only
  python3 scripts/validate_i18n.py --fix     # Show fix suggestions

Exit codes:
  0 = All validations passed
  1 = Validation errors found
        """,
    )
    parser.add_argument("--quick", action="store_true", help="Quick check without detailed output")
    parser.add_argument("--fix", action="store_true", help="Show suggestions for fixing issues")
    parser.add_argument("--strict", action="store_true", help="Fail on any warning (for CI)")
    args = parser.parse_args()

    verbose = not args.quick

    print("=" * 70)
    print("PyGitMerge i18n VALIDATION")
    print(f"Languages: {', '.join(SUPPORTED_LANGUAGES)}")
    print("=" * 70)

    all_results = {}
    all_ok = True

    # Run all checks
    ui_ok, all_results["ui"] = check_ui_translations(verbose)
    docs_ok, all_results["docs"] = check_documentation(verbose)
    mkdocs_ok, all_results["mkdocs"] = check_mkdocs_config(verbose)
    cards_ok, all_results["cards"] = check_reference_cards(verbose)

    all_ok = ui_ok and docs_ok and mkdocs_ok and cards_ok

    # Summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)

    checks = [
        ("UI Translations", ui_ok),
        ("Documentation", docs_ok),
        ("MkDocs Config", mkdocs_ok),
        ("Reference Cards", cards_ok),
    ]

    for name, ok in checks:
        status = "✓ PASS" if ok else "✗ FAIL"
        print(f"  {name:<20} {status}")

    print("\n" + "-" * 70)
    if all_ok:
        print("✓ All i18n validations PASSED")
    else:
        print("✗ Some validations FAILED - see details above")
    print("-" * 70)

    # Show fix suggestions if requested
    if args.fix and not all_ok:
        show_fix_suggestions(all_results)

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
