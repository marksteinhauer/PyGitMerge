# Adding a New Language to PyGitMerge

This guide documents the complete process for adding a new language to PyGitMerge.

## Overview

Adding a new language requires:

1. **UI Translations** (~1,800 strings) - Qt .ts/.qm files
2. **RichTooltip Translations** (~80 strings) - In help_definitions.py, added to .ts files
3. **User Documentation** (~47 markdown files) - docs/user/{lang}/
4. **MkDocs Configuration** - mkdocs_{lang}.yml
5. **Assistant Knowledge Base** - Static strings + YAML response files
6. **Integration** - Register language in i18n.py

## Prerequisites

- Python 3.10+ with PyQt6
- Qt Linguist tools (`lrelease`)
- Access to the codebase

## Step 1: UI Translation Files

### 1.1 Create the .ts File

**⚠️ CRITICAL: Use the Spanish file as template, NOT the German file!**

The Spanish (`pygitmerge_es.ts`) file is recommended because:
- It's fully and correctly translated
- It contains proper English `<source>` strings
- You only need to replace the `<translation>` content

```bash
# RECOMMENDED - Use Spanish as template
cp pygitmerge/translations/pygitmerge_es.ts pygitmerge/translations/pygitmerge_{LANG}.ts
```

**Why not German?** If you copy the German file and only partially translate it, you'll end up with a German-target-language mix. This is exactly what happened with the French translation, resulting in gibberish like "vor 4 Étiquette(en)" (German "vor 4" + French "Étiquette").

### 1.2 Update Language Attribute

Edit the new .ts file and change the language attribute:

```xml
<TS version="2.1" language="{LANG}">
```

For example, for French: `language="fr"`

### 1.3 Translate Strings (Recommended: Script-Based Approach)

The .ts file contains ~1,700 strings. **Manual translation is error-prone** - use a Python script with a translation dictionary instead.

#### 1.3.1 Create a Translation Dictionary

Create `scripts/translate_{LANG}.py`:

```python
#!/usr/bin/env python3
"""Translation dictionary for {LANGUAGE_NAME}."""

import xml.etree.ElementTree as ET

# Build your translation dictionary
# TIP: Start with common UI terms, then add more as you go
TRANSLATIONS = {
    # Menu items
    "File": "YOUR_TRANSLATION",
    "Open Repository": "YOUR_TRANSLATION",
    "Settings": "YOUR_TRANSLATION",

    # Actions
    "Commit": "YOUR_TRANSLATION",
    "Push": "YOUR_TRANSLATION",
    "Pull": "YOUR_TRANSLATION",

    # Add more translations...
}

if __name__ == "__main__":
    # Read Spanish file as template
    tree = ET.parse("pygitmerge/translations/pygitmerge_es.ts")
    root = tree.getroot()

    # Change language
    root.set('language', '{LANG}')

    # Apply translations
    translated = 0
    total = 0

    for message in root.findall('.//message'):
        source = message.find('source')
        trans = message.find('translation')

        if source is not None and trans is not None and source.text:
            total += 1
            src = source.text

            if src in TRANSLATIONS:
                trans.text = TRANSLATIONS[src]
                translated += 1
            else:
                # Keep source as fallback (shows in English)
                trans.text = src

    print(f"Translated: {translated}/{total} ({100*translated//total}%)")

    # Write output
    tree.write("pygitmerge/translations/pygitmerge_{LANG}.ts",
               encoding='utf-8', xml_declaration=True)
```

#### 1.3.2 Build Translations Iteratively

1. Run your script to see coverage: `python3 scripts/translate_{LANG}.py`
2. Test the app, note untranslated strings
3. Add translations to dictionary
4. Repeat until 95%+ coverage

#### 1.3.3 XML Structure Reference

```xml
<message>
  <source>Open Repository</source>
  <translation>YOUR TRANSLATION HERE</translation>
</message>
```

**CRITICAL: Do NOT translate placeholders!**

Placeholders like `{count}`, `{name}`, `{path}`, `{error}`, `{branch}`, etc. must remain exactly as-is:

```xml
<!-- WRONG -->
<translation>({nombre}) fichiers</translation>

<!-- CORRECT -->
<translation>({count}) fichiers</translation>
```

### 1.4 Compile the .qm File

```bash
/usr/lib/qt6/bin/lrelease pygitmerge/translations/pygitmerge_{LANG}.ts \
    -qm pygitmerge/translations/pygitmerge_{LANG}.qm
```

Or use the check script (compiles all languages):
```bash
./scripts/check_translations.sh --compile
```

**Note:** A pre-commit hook (`compile-translations`) automatically compiles all `.ts` files to `.qm` when you commit changes to `.ts` files. This ensures `.qm` files are always up-to-date.

**⚠️ WARNING:** Never run `pylupdate6` directly! It regenerates .ts files from scratch and **deletes all existing translations**. Always edit .ts files manually or use the translation scripts.

### 1.5 Register the Language

Edit `pygitmerge/utils/i18n.py`:

```python
SUPPORTED_LANGUAGES = {
    "en": "English",
    "de": "Deutsch",
    "es": "Español",
    "fr": "Français",
    "{LANG}": "{NATIVE_NAME}",  # Add your language
}
```

Use the **native name** (e.g., "Italiano" not "Italian").

## Step 1.5: RichTooltip Translations

RichTooltips are enhanced tooltips shown when hovering over toolbar buttons. They display:
- Title (e.g., "Pull")
- Description (e.g., "Fetches new commits from the remote...")
- Keyboard shortcut
- "Learn more..." link

### 1.5.1 How RichTooltips Work

The tooltip content is defined in `pygitmerge/ui/help_definitions.py` with English source strings:

```python
TOOLBAR_HELP = {
    "pullButton": HelpDefinition(
        _title="Pull",
        _description="Fetches new commits from the remote server...",
        shortcut="Ctrl+Shift+L",
        help_topic="features/remote-operations",
        _tips=["Pull regularly to avoid conflicts"],
    ),
}
```

At runtime, these strings are translated via `QApplication.translate("HelpDefinitions", ...)`.

### 1.5.2 Add RichTooltip Translations

Use the provided script to add translations:

```bash
python3 scripts/add_help_translations.py
```

Or manually add them to the .ts file under the `HelpDefinitions` context:

```xml
<context>
    <name>HelpDefinitions</name>
    <message>
        <source>Pull</source>
        <translation>YOUR_TRANSLATION</translation>
    </message>
    <message>
        <source>Fetches new commits from the remote server and merges them into your current branch.</source>
        <translation>YOUR_TRANSLATION</translation>
    </message>
    <!-- ~80 strings total -->
</context>
```

### 1.5.3 RichTooltip String List

Key strings to translate (full list in `scripts/add_help_translations.py`):

| Category | Strings |
|----------|---------|
| Toolbar buttons | Pull, Push, Fetch, Stash, Merge, Rebase, Open Repository, Refresh |
| Branch panel | Branches, Create Branch |
| Changes view | Changes, Stage All, Unstage All, Commit, Commit Message |
| History view | History, Commit Details |
| Merge editor | Merge Editor, Accept Left, Accept Right, Accept Both |
| Assistant | AI Assistant, Ask Question |
| Dialogs | Clone Repository, Upstream Rebase Detected |

Each button also has:
- A description (1-2 sentences)
- Tips (optional, 1-2 short hints)

### 1.5.4 Also Translate RichTooltip UI

The `RichTooltip` context has 2 strings:

```xml
<context>
    <name>RichTooltip</name>
    <message>
        <source>Shortcut:</source>
        <translation>YOUR_TRANSLATION</translation>
    </message>
    <message>
        <source>Learn more...</source>
        <translation>YOUR_TRANSLATION</translation>
    </message>
</context>
```

## Step 2: User Documentation

### 2.1 Create Directory Structure

```bash
cp -r docs/user/en docs/user/{LANG}
```

This copies ~47 markdown files with the correct structure.

### 2.2 Translate Markdown Files

Translate all .md files in `docs/user/{LANG}/`.

**CRITICAL: Keep link URLs unchanged!**

The filenames remain in English. Only translate the link text:

```markdown
<!-- WRONG - broken link -->
- [Qu'est-ce que Git ?](concepts/quest-ce-que-git.md)

<!-- CORRECT - working link -->
- [Qu'est-ce que Git ?](concepts/what-is-git.md)
```

### 2.3 Key Files to Translate

| File | Description |
|------|-------------|
| `index.md` | Main navigation/menu - translate carefully |
| `getting-started.md` | First-time user guide |
| `glossary.md` | Git terminology |
| `keyboard-shortcuts.md` | Shortcut reference |

### 2.4 Preserve Code Blocks

Do NOT translate content inside:
- Code blocks (```)
- Inline code (`)
- Keyboard shortcuts (`Ctrl+O`)
- Git commands (`git commit`)

## Step 3: MkDocs Configuration

MkDocs builds the documentation website. Each language needs its own config file.

### 3.1 Create mkdocs_{LANG}.yml

Copy an existing config as template:

```bash
cp mkdocs_de.yml mkdocs_{LANG}.yml
```

### 3.2 Update the Config

Edit `mkdocs_{LANG}.yml` and change:

```yaml
# Language settings
site_name: Documentation PyGitMerge  # Translate
site_description: Un client Git graphique pour tous  # Translate
site_url: https://pygitmerge.github.io/{LANG}/

theme:
  language: {LANG}  # Change to your language code
  palette:
    - toggle:
        name: Passer au mode sombre  # Translate
    - toggle:
        name: Passer au mode clair   # Translate

plugins:
  - search:
      lang: {LANG}  # Change to your language code

# Navigation - translate all menu items
nav:
  - Accueil: index.md  # Translate labels, keep file paths!
  - Démarrage: getting-started.md
  # ... etc

# Add your language to alternate
extra:
  alternate:
    - name: English
      link: /en/
      lang: en
    # ... existing languages ...
    - name: {NATIVE_NAME}  # Add your language
      link: /{LANG}/
      lang: {LANG}

# Point to your documentation directory
docs_dir: docs/user/{LANG}
```

**CRITICAL:** In the `nav` section, translate the labels but keep the file paths in English!

### 3.3 Update Other mkdocs Files

Add your language to the `extra.alternate` section in ALL mkdocs files:
- `mkdocs.yml`
- `mkdocs_de.yml`
- `mkdocs_es.yml`
- (any other language files)

## Step 4: Assistant Knowledge Base

The Assistant provides context-sensitive help. It needs translations in two places.

### 4.1 Static Response Strings

Edit `pygitmerge/assistant/knowledge_base.py` and add your language to these dictionaries:

```python
_GREETING_RESPONSES = {
    # ... existing languages ...
    "{LANG}": (
        "Your greeting message here 👋\n\n"
        "I help you with questions about PyGitMerge and Git. "
        "Ask me for example:\n\n"
        "- *How do I make a commit?*\n"
        "- *Where are the settings?*\n"
        # ... etc
    ),
}

_META_RESPONSES = {
    # ... existing languages ...
    "{LANG}": (
        "I'm the **PyGitMerge Assistant** and can help you with:\n\n"
        "✓ **Git Operations**: Commit, Push, Pull, etc.\n"
        # ... etc
    ),
}

_UNKNOWN_RESPONSES = {
    # ... existing languages ...
    "{LANG}": (
        "I couldn't find an answer to your question.\n\n"
        "Try a more specific question..."
    ),
}
```

### 4.2 YAML Response Files

The Assistant loads detailed responses from YAML files.

```bash
# Create language directory
mkdir -p docs/assistant-knowledge/responses/{LANG}

# Copy English files as template
cp docs/assistant-knowledge/responses/en/*.yaml docs/assistant-knowledge/responses/{LANG}/
```

Files to translate:
- `how_to.yaml` - "How do I..." questions
- `what_is.yaml` - "What is..." questions
- `where_is.yaml` - "Where is..." questions
- `shortcuts.yaml` - Keyboard shortcut info
- `troubleshooting.yaml` - Problem solutions

Each YAML file contains entries like:

```yaml
entries:
  - intent: HOW_TO
    topic: COMMIT
    questions:
      - "How do I make a commit?"  # Translate
      - "How to commit changes?"   # Translate
    answer_pygitmerge: |
      To commit in PyGitMerge:  # Translate the answer
      1. Stage your changes...
      # ... etc
```

**CRITICAL:** Keep `intent` and `topic` values in English (they are enum keys)!

## Step 5: Verification

### 5.0 Run Comprehensive Validation Script (Recommended)

The easiest way to check translation completeness is using the validation script:

```bash
# Full validation with detailed output
python3 scripts/validate_i18n.py

# Quick check (summary only)
python3 scripts/validate_i18n.py --quick

# Show fix suggestions for any issues
python3 scripts/validate_i18n.py --fix
```

This script checks ALL translation components:
1. **UI Translations** (.ts/.qm files) - string counts, empty translations, .qm freshness
2. **User Documentation** (docs/user/{lang}/) - missing files compared to English
3. **MkDocs Configuration** - language switcher setup
4. **Assistant Knowledge Base** - YAML response files

The script is also integrated as a **pre-commit hook** and runs automatically when you commit changes to translation-related files.

**Pre-commit hooks for i18n:**
1. `compile-translations` - Automatically compiles `.ts` files to `.qm` when committing
2. `validate-i18n` - Validates translation completeness (runs after compile)

### 5.1 Check UI Translation Completeness

**CRITICAL:** Before testing in the app, verify that the .ts file has ALL strings translated. A partially translated .ts file will cause a mixed-language UI (the most confusing user experience).

```bash
# Count total translation entries in each language
echo "Translation string counts:"
for f in pygitmerge/translations/pygitmerge_*.ts; do
  lang=$(basename "$f" .ts | sed 's/pygitmerge_//')
  total=$(grep -c '<source>' "$f")
  empty=$(grep -c '<translation></translation>' "$f" || echo 0)
  unfinished=$(grep -c 'type="unfinished"' "$f" || echo 0)
  echo "  $lang: $total total, $empty empty, $unfinished unfinished"
done

# All languages should have approximately the same count (~1700)
# Empty and unfinished should be 0 for a complete translation
```

**If counts don't match:** The new language is missing translations. Compare with a working language:

```bash
# Extract all source strings from German (known good)
grep '<source>' pygitmerge/translations/pygitmerge_de.ts | sort > /tmp/de_sources.txt

# Extract all source strings from new language
grep '<source>' pygitmerge/translations/pygitmerge_{LANG}.ts | sort > /tmp/new_sources.txt

# Find missing strings
diff /tmp/de_sources.txt /tmp/new_sources.txt | grep '^<' | head -20
```

### 5.2 Check .ts File Integrity

```bash
source .venv/bin/activate
python3 -c "
from pygitmerge.utils.i18n import SUPPORTED_LANGUAGES, get_translations_dir
from pathlib import Path

print('Supported:', SUPPORTED_LANGUAGES)

for lang in SUPPORTED_LANGUAGES:
    if lang == 'en':
        continue
    qm = get_translations_dir() / f'pygitmerge_{lang}.qm'
    status = '✓' if qm.exists() else '✗ MISSING'
    print(f'{status} {lang}: {qm.name}')
"
```

### 5.3 Systematic UI Walkthrough

**CRITICAL:** After switching to the new language, manually verify EVERY UI area:

```markdown
### UI Completeness Checklist

#### Main Menu
- [ ] File menu (all items)
- [ ] Edit menu (all items)
- [ ] View menu (all items)
- [ ] Git menu (all items)
- [ ] Tools menu (all items)
- [ ] Help menu (all items)

#### Toolbar
- [ ] All toolbar buttons have translated tooltips
- [ ] All toolbar button labels (if visible)

#### Main Tabs
- [ ] History tab label
- [ ] Changes tab label
- [ ] Files tab label

#### History Tab
- [ ] "Commit-Historie" header
- [ ] Column headers (SHA, Author, Date, Message)
- [ ] "Changed Files" panel header
- [ ] "Files" tree header
- [ ] "Select a commit to see changed files" placeholder
- [ ] Search placeholder text
- [ ] Branch filter dropdown

#### Changes Tab
- [ ] All labels and buttons
- [ ] Staged/Unstaged section headers
- [ ] Commit message placeholder

#### Files Tab
- [ ] All labels and buttons

#### Dialogs (open each one)
- [ ] Settings dialog
- [ ] Help dialog (including navigation menu!)
- [ ] Clone dialog
- [ ] Branch dialogs
- [ ] Merge dialog
- [ ] All other dialogs

#### Context Menus
- [ ] Right-click on commit
- [ ] Right-click on file
- [ ] Right-click on branch

#### Status Bar
- [ ] All status messages
```

**If ANY element shows wrong language:** The translation is incomplete. Find and fix the missing string.

### 5.4 Test in App

```bash
./run.sh
# Go to Settings → Language → Select new language
# Verify UI text changes
# Check for placeholder errors (KeyError)
```

### 3.3 Check Documentation

```bash
# Verify all files exist
find docs/user/{LANG} -name "*.md" | wc -l
# Should be ~47

# Check for broken links in index.md
grep -o '\[.*\](.*\.md)' docs/user/{LANG}/index.md | head -10
```

## Quality Verification

**CRITICAL:** Always verify translation quality before considering the work complete. Poor machine translation can produce mixed-language gibberish that looks translated but is unusable.

### 4.1 Check for English Remnants in Documentation

```bash
# Find files with English headings (should return nothing)
grep -l "## How\|## When\|## What\|## Why\|### Before\|### After" docs/user/{LANG}/**/*.md

# Find files with common English phrases
grep -l "you will\|you can\|this will\|click on\|right-click" docs/user/{LANG}/**/*.md

# Count files with potential issues
echo "Files with English content:"
for f in docs/user/{LANG}/**/*.md docs/user/{LANG}/*.md; do
  if grep -qiE '\b(the|you|when|what|how|your|into|from|with|this|that)\b' "$f" 2>/dev/null; then
    # Exclude false positives (code blocks, URLs)
    count=$(grep -vE '^\s*```|^\s*`|http|\.md\)' "$f" | grep -ciE '\b(the|you|when|what|how|your)\b')
    if [ "$count" -gt 5 ]; then
      echo "  $f ($count matches)"
    fi
  fi
done
```

### 4.2 Detect Mixed-Language Gibberish

Bad machine translation often produces text like:
```
"Merging combines le travail from two branches"  ← WRONG (mixed EN/FR)
"La fusion combine le travail de deux branches"  ← CORRECT (pure French)
```

**Check for this pattern:**
```bash
# Sample check: read first 20 lines of each file and look for English articles
for f in docs/user/{LANG}/concepts/*.md docs/user/{LANG}/features/*.md; do
  mixed=$(head -20 "$f" | grep -cE '\b(the|a|an|is|are|you|your)\b' 2>/dev/null || echo 0)
  if [ "$mixed" -gt 3 ]; then
    echo "MIXED LANGUAGE: $f"
    head -5 "$f"
    echo "---"
  fi
done
```

### 4.3 Spot-Check Critical Files

Manually verify these high-visibility files:

```bash
# Check getting-started.md (first thing users see)
head -30 docs/user/{LANG}/getting-started.md

# Check index.md (main landing page)
head -30 docs/user/{LANG}/index.md

# Check a concept file
head -30 docs/user/{LANG}/concepts/what-is-git.md

# Check a feature file
head -30 docs/user/{LANG}/features/changes-view.md
```

**What to look for:**
- All headings in target language
- No English articles (the, a, an) mixed with target language
- Natural-sounding sentences (not word-by-word translation)
- Proper grammar and punctuation for target language

### 4.4 Verify UI Translation Quality

```bash
# Check .ts file for untranslated strings (translation = source)
grep -B1 '<translation>' pygitmerge/translations/pygitmerge_{LANG}.ts | \
  grep -A1 '<source>' | \
  awk '/<source>/{s=$0} /<translation>/{if(index($0,s)>0) print s}' | head -20

# Check for German remnants if copied from German template
grep -c "öffnen\|schließen\|Datei\|Ordner" pygitmerge/translations/pygitmerge_{LANG}.ts
# Should be 0 for non-German languages
```

### 4.5 Quality Checklist

Add these to your verification process:

```markdown
### Quality Verification
- [ ] No English headings in markdown files (grep check passed)
- [ ] No mixed-language sentences (spot-check passed)
- [ ] getting-started.md reads naturally in target language
- [ ] index.md reads naturally in target language
- [ ] At least 5 random files spot-checked and verified
- [ ] .ts file has no untranslated strings
- [ ] .ts file has no source-language remnants (if copied from template)
```

### 4.6 Common Quality Issues

| Symptom | Cause | Fix |
|---------|-------|-----|
| Mixed EN/target language | Bad machine translation | Retranslate entire file manually |
| English headings only | Incomplete translation | Translate all `## ` and `### ` lines |
| Technical terms in English | Intentional or oversight | Keep if standard (Git, commit), translate if not |
| Awkward phrasing | Word-by-word translation | Rewrite for natural flow |

## Common Issues

### KeyError on Startup

**Cause:** Placeholders were translated

**Symptoms:**
```
KeyError: 'nombre'
  File "pygitmerge/...", line X
    return text.format(**kwargs)
```

**Fix:** Search for translated placeholders and restore them:
```bash
# Find wrong placeholders (example for French)
grep -n "{nom}" pygitmerge/translations/pygitmerge_fr.ts
grep -n "{nombre}" pygitmerge/translations/pygitmerge_fr.ts
grep -n "{erreur}" pygitmerge/translations/pygitmerge_fr.ts

# Common placeholder translations to fix:
sed -i 's/{nombre}/{count}/g' pygitmerge/translations/pygitmerge_fr.ts
sed -i 's/{nom}/{name}/g' pygitmerge/translations/pygitmerge_fr.ts
sed -i 's/{erreur}/{error}/g' pygitmerge/translations/pygitmerge_fr.ts
sed -i 's/{chemin}/{path}/g' pygitmerge/translations/pygitmerge_fr.ts
sed -i 's/{branche}/{branch}/g' pygitmerge/translations/pygitmerge_fr.ts
sed -i 's/{distant}/{remote}/g' pygitmerge/translations/pygitmerge_fr.ts
sed -i 's/{amont}/{upstream}/g' pygitmerge/translations/pygitmerge_fr.ts
sed -i 's/{nouveau}/{new}/g' pygitmerge/translations/pygitmerge_fr.ts
sed -i 's/{ancien}/{old}/g' pygitmerge/translations/pygitmerge_fr.ts
sed -i 's/{taille}/{size}/g' pygitmerge/translations/pygitmerge_fr.ts
sed -i 's/{ligne}/{line}/g' pygitmerge/translations/pygitmerge_fr.ts
sed -i 's/{total}/{total}/g' pygitmerge/translations/pygitmerge_fr.ts
sed -i 's/{actuel}/{current}/g' pygitmerge/translations/pygitmerge_fr.ts

# Recompile after fixing
/usr/lib/qt6/bin/lrelease pygitmerge/translations/pygitmerge_fr.ts \
    -qm pygitmerge/translations/pygitmerge_fr.qm
```

### Broken Documentation Links

**Cause:** Link URLs were translated

**Symptoms:** 404 errors when clicking documentation links

**Fix:** Restore English URLs while keeping translated text:
```markdown
<!-- Fix this -->
[Branches](concepts/branches.md)  ✓ correct
[Branches](concepts/branchees.md) ✗ wrong - file doesn't exist

<!-- Also check these patterns -->
[Qu'est-ce que Git ?](concepts/what-is-git.md)     ✓ correct
[Qu'est-ce que Git ?](concepts/quest-ce-que-git.md) ✗ wrong
```

**Prevention:** Use the link protection script (see Automated Translation Tips).

### Word Corruption in Translations

**Cause:** Using simple string replace instead of word boundary regex

**Symptoms:**
```
"data" becomes "duntune" (if "a" → "une")
"branch" becomes "brgitche" (if "an" → "git")
```

**Fix:** Always use word boundary regex:
```python
import re
# Instead of: text.replace("word", "translation")
text = re.sub(r'\bword\b', "translation", text)
```

### Missing .qm File

**Cause:** Forgot to compile or lrelease not found

**Fix:**
```bash
# Find lrelease
which lrelease || find /usr -name "lrelease*" 2>/dev/null

# On Ubuntu/Debian with Qt6:
/usr/lib/qt6/bin/lrelease pygitmerge/translations/pygitmerge_{LANG}.ts \
    -qm pygitmerge/translations/pygitmerge_{LANG}.qm

# Or install if missing:
sudo apt install qt6-tools-dev-tools
```

### Assistant Not Responding in New Language

**Cause:** Missing entries in `knowledge_base.py` or YAML files

**Symptoms:** Assistant responds in English fallback

**Fix:**
1. Check `knowledge_base.py` has all three dictionaries:
   - `_GREETING_RESPONSES["{LANG}"]`
   - `_META_RESPONSES["{LANG}"]`
   - `_UNKNOWN_RESPONSES["{LANG}"]`

2. Verify YAML directory exists:
   ```bash
   ls docs/assistant-knowledge/responses/{LANG}/
   # Should show: how_to.yaml, what_is.yaml, where_is.yaml, shortcuts.yaml, troubleshooting.yaml
   ```

3. Check YAML syntax:
   ```bash
   python3 -c "import yaml; yaml.safe_load(open('docs/assistant-knowledge/responses/{LANG}/how_to.yaml'))"
   ```

### Language Not Appearing in Settings

**Cause:** Not added to `SUPPORTED_LANGUAGES` in `i18n.py`

**Fix:**
```python
# pygitmerge/utils/i18n.py
SUPPORTED_LANGUAGES = {
    "en": "English",
    "de": "Deutsch",
    "es": "Español",
    "fr": "Français",
    "{LANG}": "{NATIVE_NAME}",  # Add this line
}
```

### UI Strings Not Translated (Missing self.tr())

**Cause:** Some UI strings are hardcoded without `self.tr()` wrapper

**Symptoms:** Specific UI elements remain in English even after switching language

**Common locations to check:**
```python
# WRONG - not translatable
self._header = QLabel("Changed Files")
self._tree.setHeaderLabel("Files")

# CORRECT - translatable
self._header = QLabel(self.tr("Changed Files"))
self._tree.setHeaderLabel(self.tr("Files"))
```

**Files that commonly have this issue:**
- `pygitmerge/ui/commit_files_widget.py` - "Changed Files", "Files", "Select a commit..."
- `pygitmerge/ui/commit_compare_dialog.py` - "Changed Files"
- Any widget with QLabel, QGroupBox, or setHeaderLabel calls

**Fix:** Search for hardcoded strings and wrap in `self.tr()`:
```bash
# Find potentially untranslated strings
grep -rn 'QLabel("' pygitmerge/ui/ | grep -v 'self.tr'
grep -rn 'setHeaderLabel("' pygitmerge/ui/ | grep -v 'self.tr'
grep -rn 'QGroupBox("' pygitmerge/ui/ | grep -v 'self.tr'
grep -rn 'setText("' pygitmerge/ui/ | grep -v 'self.tr'
```

### Help Dialog Navigation Not Translated

**Cause:** The `DOC_STRUCTURE` dictionary in `help_dialog.py` uses strings that need translations in the .ts file

**Symptoms:** Help dialog navigation menu shows English while content is translated

**The issue:** `lupdate` doesn't automatically extract strings from dictionaries like `DOC_STRUCTURE`. Even though the code uses `self.tr(section_name)`, the translation entries must be manually added.

**Fix:** Add all DOC_STRUCTURE keys to the .ts file under the HelpDialog context:
```xml
<context>
    <name>HelpDialog</name>
    <!-- Add these entries manually -->
    <message>
      <source>Complete Tutorial</source>
      <translation>Tutoriel complet</translation>
    </message>
    <message>
      <source>Getting Started</source>
      <translation>Démarrage</translation>
    </message>
    <message>
      <source>Git Concepts</source>
      <translation>Concepts Git</translation>
    </message>
    <!-- ... all other DOC_STRUCTURE keys ... -->
</context>
```

**Full list of keys to translate:**
- Main sections: Complete Tutorial, Getting Started, Git Concepts, Features, Best Practices, Glossary, Keyboard Shortcuts, Troubleshooting
- Git Concepts children: What is Git?, Repositories, Branches, Commits, Merging, Rebasing, Force-Push, Conflicts, Remotes
- Features children: Changes View, Files View, History, Graph View, Panels, Merge Editor, Word-Level Merge, Merge Files, File Compare, Directory Compare, File History, Branch Management, Tags, Checkout Commit, Reset, Remote Operations, Authentication, Stash, Amend Commit, Repositories Panel, Git Commands, Shell, Assistant, Settings
- Best Practices children: Branch Naming, Commit Messages, Merge vs. Rebase, GitHub Flow, GitFlow, Trunk-Based, Choosing a Workflow

### Help Dialog DOC_STRUCTURE Has Mixed Languages

**Cause:** The `DOC_STRUCTURE` dictionary in `help_dialog.py` contains non-English keys

**Symptoms:** Some navigation items appear in wrong language regardless of settings

**Example of the problem:**
```python
# WRONG - mixed languages in DOC_STRUCTURE
DOC_STRUCTURE = {
    "Features": {
        "children": {
            "KI-Assistent": {"topic": "features/assistant"},  # German!
        }
    },
    "Best Practices": {
        "children": {
            "Branch-Benennung": {"topic": "best-practices/branch-naming"},  # German!
            "Workflow wählen": {"topic": "best-practices/workflows/choosing"},  # German!
        }
    },
}
```

**Fix:** Use consistent English keys in DOC_STRUCTURE:
```python
# CORRECT - English keys (will be translated via self.tr())
DOC_STRUCTURE = {
    "Features": {
        "children": {
            "Assistant": {"topic": "features/assistant"},
        }
    },
    "Best Practices": {
        "children": {
            "Branch Naming": {"topic": "best-practices/branch-naming"},
            "Choosing a Workflow": {"topic": "best-practices/workflows/choosing"},
        }
    },
}
```

**Important:** After changing DOC_STRUCTURE keys, update ALL .ts files with the new English source strings.

## Checklist

```markdown
## New Language: {LANGUAGE_NAME}

### UI Translation
- [ ] Created pygitmerge/translations/pygitmerge_{LANG}.ts
- [ ] Translated all ~1,700 strings
- [ ] Verified placeholders NOT translated ({count}, {name}, etc.)
- [ ] Compiled .qm file
- [ ] Added to SUPPORTED_LANGUAGES in i18n.py
- [ ] Tested in app - no KeyError

### Help Dialog
- [ ] Verified DOC_STRUCTURE in help_dialog.py uses English keys
- [ ] Added HelpDialog navigation translations to .ts file (48 strings)
- [ ] Verified all UI strings have self.tr() wrapper

### Documentation
- [ ] Created docs/user/{LANG}/ directory
- [ ] Translated all ~47 markdown files
- [ ] Verified links in index.md point to existing files
- [ ] Preserved code blocks and shortcuts
- [ ] **Quality check:** No English headings remain (grep check)
- [ ] **Quality check:** No mixed-language gibberish (spot-check 5+ files)
- [ ] **Quality check:** getting-started.md reads naturally
- [ ] **Quality check:** index.md reads naturally

### MkDocs
- [ ] Created mkdocs_{LANG}.yml
- [ ] Translated nav labels (kept file paths in English)
- [ ] Added language to extra.alternate in ALL mkdocs files
- [ ] Tested: mkdocs serve -f mkdocs_{LANG}.yml

### Assistant
- [ ] Added {LANG} to _GREETING_RESPONSES in knowledge_base.py
- [ ] Added {LANG} to _META_RESPONSES in knowledge_base.py
- [ ] Added {LANG} to _UNKNOWN_RESPONSES in knowledge_base.py
- [ ] Created docs/assistant-knowledge/responses/{LANG}/
- [ ] Translated all YAML files (how_to, what_is, where_is, shortcuts, troubleshooting)

### Final
- [ ] App starts without errors
- [ ] Language appears in Settings → Language
- [ ] UI displays in new language
- [ ] Help documentation accessible
- [ ] Assistant responds in new language
```

## Automated Translation Tips

### Using Python Scripts for Bulk Translation

When translating large files, use word boundary regex to avoid corrupting words:

```python
import re

# WRONG - corrupts words containing the search term
text = text.replace("a", "une")  # "data" becomes "duntune"

# CORRECT - only replaces whole words
text = re.sub(r'\b' + re.escape("a") + r'\b', "une", text)
```

### Translation Dictionary Approach

Build a comprehensive translation dictionary:

```python
TRANSLATIONS = {
    # UI elements
    "Open Repository": "Ouvrir un dépôt",
    "Settings": "Paramètres",
    "Commit": "Valider",

    # Common phrases
    "Click": "Cliquez",
    "Select": "Sélectionnez",

    # IMPORTANT: Sort by length (longest first) to avoid partial matches
}

# Sort by length descending
sorted_translations = sorted(TRANSLATIONS.items(), key=lambda x: len(x[0]), reverse=True)
```

### Protecting Placeholders During Translation

Extract placeholders before translation, restore after:

```python
import re

def protect_placeholders(text):
    """Extract placeholders and replace with tokens."""
    placeholders = {}
    pattern = r'\{[a-z_]+\}'

    def replace(match):
        token = f"__PH{len(placeholders)}__"
        placeholders[token] = match.group(0)
        return token

    protected = re.sub(pattern, replace, text)
    return protected, placeholders

def restore_placeholders(text, placeholders):
    """Restore original placeholders."""
    for token, original in placeholders.items():
        text = text.replace(token, original)
    return text

# Usage
text = "Found {count} files in {path}"
protected, placeholders = protect_placeholders(text)
translated = translate(protected)  # Your translation logic
final = restore_placeholders(translated, placeholders)
```

### Known Placeholders to Preserve

Complete list of placeholders used in PyGitMerge:

| Placeholder | Usage |
|-------------|-------|
| `{count}` | Number of items |
| `{name}` | File/branch/remote name |
| `{path}` | File/directory path |
| `{error}` | Error message |
| `{branch}` | Branch name |
| `{remote}` | Remote name |
| `{upstream}` | Upstream branch |
| `{hash}` | Commit hash |
| `{author}` | Commit author |
| `{date}` | Date/time |
| `{message}` | Commit message |
| `{old}` | Old value |
| `{new}` | New value |
| `{size}` | File size |
| `{line}` | Line number |
| `{total}` | Total count |
| `{current}` | Current item |
| `{percent}` | Percentage |

### Protecting Markdown Links

When translating markdown, protect link URLs:

```python
import re

def translate_markdown_preserving_links(text, translate_func):
    """Translate markdown text while preserving link URLs."""
    links = {}

    # Extract links: [text](url)
    def extract_link(match):
        token = f"__LINK{len(links)}__"
        links[token] = match.group(2)  # URL only
        return f"[{match.group(1)}]({token})"

    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', extract_link, text)

    # Translate (link text will be translated, URL is tokenized)
    translated = translate_func(text)

    # Restore URLs
    for token, url in links.items():
        translated = translated.replace(token, url)

    return translated
```

## mkdocs.yml vs Language-Specific Configs

There are two approaches for MkDocs configuration:

### Main mkdocs.yml with i18n Plugin

The main `mkdocs.yml` uses the i18n plugin for multi-language support:

```yaml
plugins:
  - i18n:
      languages:
        - locale: en
          default: true
          name: English
          build: true
        - locale: de
          name: Deutsch
          build: true
        - locale: fr          # Add new language here
          name: Français
          build: true
```

### Language-Specific Config Files

Individual files like `mkdocs_fr.yml` use `extra.alternate` for the language switcher:

```yaml
extra:
  alternate:
    - name: English
      link: /en/
      lang: en
    - name: Français      # Add to ALL language configs
      link: /fr/
      lang: fr
```

**Remember:** When adding a new language, update BOTH:
1. The `languages` list in `mkdocs.yml`
2. The `extra.alternate` section in ALL `mkdocs_{LANG}.yml` files

## Lessons Learned (French Translation)

### The Root Cause: Wrong Template + Partial Translation

The French translation initially failed catastrophically because:

1. **German file used as template** instead of Spanish
2. **Partial, word-by-word translation** instead of complete string translation
3. **Result: German-French gibberish** like "vor 4 Étiquette(en)" in the UI

**What happened:**
- Someone copied `pygitmerge_de.ts` (German) to create the French file
- They then did find-and-replace for individual words (e.g., "Tag" → "Étiquette")
- But German "Tag" means "day", not "tag/label" - so "4 Tage" (4 days) became "4 Étiquette(s)"
- ~615 German words remained in the "French" file
- The UI showed a confusing mix of German and French text

**The fix required:**
- Regenerating the entire .ts file from scratch
- Using Spanish as the template (correctly translated)
- Creating Python scripts with comprehensive translation dictionaries
- Final result: 1697/1701 strings (99%) properly translated

### What Went Wrong (Detailed)

1. **Wrong template file** → German-French mix → Unusable UI
2. **Partial translation** → 615 German words remained → Confusing mix
3. **Word-level instead of string-level translation** → "Tag" context lost → Wrong translation
4. **Placeholders translated** → `{count}` became `{nombre}` → KeyError on startup
5. **Link URLs translated** → `concepts/what-is-git.md` became `concepts/quest-ce-que-git.md` → 404 errors
6. **Word corruption** → Simple replace changed "a" inside words → Gibberish text
7. **Incomplete scope** → Forgot Assistant YAML files and MkDocs configs initially
8. **Missing self.tr() wrappers** → UI strings in `commit_files_widget.py` stayed English
9. **Mixed language keys in DOC_STRUCTURE** → Help dialog navigation had German/English mix
10. **HelpDialog translations not in .ts file** → Navigation menu showed English (lupdate doesn't extract from dictionaries)

### What Worked Well (The Fix)

1. **Using Spanish as template** → Correct English source strings preserved
2. **Python script with translation dictionary** → Consistent, complete translations
3. **Word boundary regex** → Clean translations without corruption
4. **Placeholder extraction** → Zero placeholder-related errors after fix
5. **Iterative approach** → Run script, check coverage, add translations, repeat
6. **Systematic checklist** → Nothing forgotten

### Prevention Checklist

Before starting a new translation, verify:

- [ ] **Template is Spanish** (not German) - it's fully and correctly translated
- [ ] **You have a translation dictionary** - not doing find-and-replace
- [ ] **You understand context** - "Tag" in German means "day", not "label"
- [ ] **You're translating complete strings** - not individual words

### Recommended Order

1. Register language in `i18n.py` first
2. Create translation dictionary Python script
3. UI translations (`.ts` file) - test immediately, iterate
4. Documentation - verify links
5. MkDocs configs - all files
6. Assistant knowledge base - last (optional but recommended)

## Time Estimate

Based on experience with French translation:

| Task | Files/Strings | Approximate Effort |
|------|---------------|-------------------|
| UI Translation | 1,700 strings | Main effort |
| Documentation | 47 files, ~10,000 lines | Significant effort |
| MkDocs Configuration | 4+ files | Minimal |
| Assistant Knowledge Base | 5 YAML + 3 Python strings | Moderate |
| Integration & Testing | - | Minimal |
| Bug fixes (placeholders, links) | - | Variable |

## File Locations Summary

```
pygitmerge/
├── translations/
│   ├── pygitmerge_{LANG}.ts    # Source translations (XML)
│   └── pygitmerge_{LANG}.qm    # Compiled translations (binary)
├── utils/
│   └── i18n.py                 # SUPPORTED_LANGUAGES dict
├── assistant/
│   └── knowledge_base.py       # Static response strings

docs/
├── user/
│   └── {LANG}/                 # Documentation folder
│       ├── index.md            # Main navigation
│       ├── getting-started.md
│       ├── glossary.md
│       ├── keyboard-shortcuts.md
│       ├── concepts/
│       ├── features/
│       ├── best-practices/
│       ├── troubleshooting/
│       └── tutorial/
└── assistant-knowledge/
    └── responses/
        └── {LANG}/             # Assistant YAML responses
            ├── how_to.yaml
            ├── what_is.yaml
            ├── where_is.yaml
            ├── shortcuts.yaml
            └── troubleshooting.yaml

# Root directory
mkdocs_{LANG}.yml               # MkDocs configuration
```
