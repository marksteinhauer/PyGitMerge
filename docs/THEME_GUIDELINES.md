# PyGitMerge Theme Guidelines

Best practices and guidelines for theme-aware UI development in PyGitMerge.

**Related**: [ARCHITECTURE.md](ARCHITECTURE.md)

---

## Overview

PyGitMerge supports 5 themes (System, Light, Warm Light, Dark, Midnight) through a centralized QSS-based theme system. All UI components should be theme-aware to ensure consistent appearance and proper readability across all themes.

---

## Theme System Architecture

### Components

1. **QSS Theme Files** (`pygitmerge/styles/`)
   - `theme_light.qss`
   - `theme_dark.qss`
   - `theme_warm_light.qss`
   - `theme_midnight.qss`

2. **Theme Application** (`pygitmerge/main.py`)
   - `apply_theme_to_app()` (lines 344-389)
   - `get_dark_palette()` (lines 213-259)
   - `load_stylesheet()` (lines 30-63)

3. **Centralized Colors** (`pygitmerge/ui/merge_editor_components/colors.py`)
   - `get_diff_colors()` - Diff highlighting colors
   - `get_graph_colors()` - Git graph branch colors
   - `is_dark_theme()` - Theme detection helper

4. **Settings** (`pygitmerge/ui/settings_dialog.py`)
   - Theme selection UI (lines 124-125)

---

## ✅ Best Practices

### 1. Use QSS Classes (Preferred Approach)

Define styles in QSS files and apply via properties:

```python
# ✅ CORRECT - Theme-aware via QSS
widget.setProperty("class", "warning-text")
# Or
widget.setProperty("priority", "critical")
```

**QSS Definition** (in all theme files):
```css
QLabel[priority="critical"] {
    color: #d73a49;
    background-color: #ffeef0;
    border-left: 3px solid #d73a49;
}

.warning-text {
    color: #b08800;
}
```

**Advantages:**
- ✅ Centrally maintained in QSS files
- ✅ Automatically theme-aware
- ✅ Consistent across application
- ✅ Easy to update all instances

### 2. Use QPalette for Standard Colors

For standard UI elements, use QPalette color roles:

```python
# ✅ CORRECT - Uses theme colors
widget.setStyleSheet("color: palette(text);")
widget.setStyleSheet("background-color: palette(base);")
```

**Common QPalette Roles:**
- `palette(text)` - Standard text color
- `palette(base)` - Background for text entry
- `palette(button)` - Button background
- `palette(window)` - Window background
- `palette(highlight)` - Selection highlight
- `palette(mid)` - Middle contrast color

### 3. Use Helper Functions for Special Cases

For colors that need runtime theme detection:

```python
# ✅ CORRECT - Uses theme-aware helper
from pygitmerge.ui.merge_editor_components.colors import get_diff_colors, get_graph_colors

colors = get_diff_colors()
self._added_bg = colors.ADDED_BG
self._deleted_bg = colors.DELETED_BG

# Graph colors
graph_colors = get_graph_colors()
self._branch_colors = graph_colors.BRANCH_COLORS
```

**Use Cases:**
- Syntax highlighting (diff views, code editors)
- Graph visualization (commit graph, branch colors)
- Semantic colors (success, warning, error, info)

### 4. Avoid Transparent Unless Necessary

Don't set `background: transparent;` unless explicitly needed:

```python
# ❌ UNNECESSARY - Default is already transparent
label.setStyleSheet("background: transparent;")

# ✅ CORRECT - Only set when overriding
# (e.g., when parent has background and you need transparency)
label.setStyleSheet("background: transparent;")  # Only if parent has bg
```

---

## ⚠️ Common Pitfalls

### 1. Hardcoded Colors Break Themes

```python
# ❌ WRONG - Hardcoded color ignores theme
widget.setStyleSheet("color: #ff0000;")
widget.setStyleSheet("background-color: #123456;")

# ✅ CORRECT - Use theme colors
widget.setProperty("class", "error-text")
# Or
widget.setStyleSheet("color: palette(text);")
```

**Why it's bad:**
- Red text on dark theme might be unreadable
- Dark backgrounds in light theme look wrong
- No way to adapt to theme changes

### 2. QPalette Direct Manipulation

```python
# ❌ WRONG - Overrides theme palette
palette = widget.palette()
palette.setColor(QPalette.ColorRole.Window, QColor("#123456"))
widget.setPalette(palette)

# ✅ CORRECT - Let theme handle it
# Use QSS or rely on theme's palette
widget.setProperty("class", "highlight-widget")
```

**Why it's bad:**
- Breaks theme system completely
- Widget won't update on theme change
- Hard to maintain

### 3. setStyleSheet() with Multiple Properties

```python
# ❌ WRONG - Hardcoded, theme-ignorant
widget.setStyleSheet("""
    QLabel {
        color: #ffffff;
        background-color: #1e1e1e;
        border: 1px solid #3e3e3e;
    }
""")

# ✅ CORRECT - Use QSS class in theme files
widget.setProperty("class", "status-label")
# Define in theme_*.qss with appropriate colors for each theme
```

### 4. Mixing Approaches Inconsistently

```python
# ❌ CONFUSING - Inconsistent styling
widget1.setStyleSheet("color: #ff0000;")
widget2.setProperty("class", "error-text")
widget3.palette().setColor(QPalette.ColorRole.Foreground, QColor("#ff0000"))

# ✅ CONSISTENT - Same approach for similar widgets
widget1.setProperty("class", "error-text")
widget2.setProperty("class", "error-text")
widget3.setProperty("class", "error-text")
```

---

## 🎨 Color Categories

### Semantic Colors

Use centralized semantic colors from `colors.py`:

```python
class DiffColors:
    # Success/Added
    ADDED_BG = QColor("#e6ffed")
    ADDED_FG = QColor("#24292e")

    # Error/Deleted
    DELETED_BG = QColor("#ffeef0")
    DELETED_FG = QColor("#24292e")

    # Warning
    WARNING_FG = QColor("#b08800")

    # Info
    # (Add as needed)
```

### Graph Colors

Branch colors for commit graph:

```python
class LightGraphColors:
    BRANCH_COLORS = [
        QColor("#0366d6"),  # Blue
        QColor("#28a745"),  # Green
        QColor("#d73a49"),  # Red
        # ... 8 total colors
    ]

class DarkGraphColors:
    BRANCH_COLORS = [
        QColor("#58a6ff"),  # Light Blue
        QColor("#3fb950"),  # Light Green
        QColor("#f85149"),  # Light Red
        # ... 8 total colors
    ]
```

---

## 📋 Implementation Checklist

When creating new UI components:

- [ ] **No hardcoded colors** - Use QSS classes or QPalette
- [ ] **Test in all themes** - System, Light, Warm Light, Dark, Midnight
- [ ] **Check contrast** - Ensure text is readable on all backgrounds
- [ ] **Use semantic colors** - Success=green, Error=red, Warning=yellow
- [ ] **Follow existing patterns** - Check similar widgets for consistency
- [ ] **Document exceptions** - If intentionally theme-independent, add comment

---

## 🔧 Refactoring Existing Code

When fixing theme-ignorant code:

1. **Identify the problem**
   - Hardcoded colors (`QColor(...)`, `#hexcode`)
   - Direct palette manipulation
   - Inline `setStyleSheet()` with colors

2. **Choose the right approach**
   - **Reusable styles** → QSS classes in theme files
   - **Standard colors** → QPalette roles
   - **Special cases** → Helper functions (`get_diff_colors()`)

3. **Implement the fix**
   - Add QSS classes to all 4 theme files (if using QSS)
   - Use `setProperty("class", "...")` in Python
   - Or use `get_xxx_colors()` helper functions

4. **Test thoroughly**
   - Load each theme and verify appearance
   - Check contrast and readability
   - Ensure no visual regressions

---

## 📚 Examples from Codebase

### Example 1: Proactive Hints (Priority Levels)

**Before** (theme-ignorant):
```python
PRIORITY_STYLES = {
    "critical": "color: white; background-color: #d73a49;",
    "high": "color: white; background-color: #f9826c;",
    # ...
}
widget.setStyleSheet(PRIORITY_STYLES[priority])
```

**After** (theme-aware):
```python
# Python
widget.setProperty("priority", priority)

# QSS (in all theme files)
ProactiveHint[priority="critical"] {
    color: #ffffff;
    background-color: #d73a49;
    border-left: 3px solid #cb2431;
}
```

### Example 2: Graph Branch Colors

**Before** (hardcoded):
```python
self._branch_colors = [
    QColor("#0366d6"),
    QColor("#28a745"),
    # ...
]
```

**After** (theme-aware):
```python
from pygitmerge.ui.merge_editor_components.colors import get_graph_colors

def _init_colors(self):
    graph_colors = get_graph_colors()
    self._branch_colors = graph_colors.BRANCH_COLORS
```

### Example 3: Rich Tooltips

**Before** (QPalette manipulation):
```python
palette = self.palette()
palette.setColor(QPalette.ColorRole.Window, QColor("#2d2d30"))
palette.setColor(QPalette.ColorRole.WindowText, QColor("#ffffff"))
self.setPalette(palette)
```

**After** (QSS-based):
```python
# Python - no palette manipulation needed

# QSS (in theme files)
RichTooltip {
    background-color: #2d2d30;
    color: #ffffff;
    border: 1px solid #454545;
}
```

---

## 🚫 Intentional Exceptions

Some components are intentionally theme-independent:

1. **Onboarding Tour** (`onboarding_tour.py`)
   - Custom branded styling
   - Should NOT be changed

2. **Dialog Overlay** (`dialog_overlay.py`)
   - Semi-transparent overlay (rgba(0, 0, 0, 0.5))
   - Works consistently across all themes

3. **Theme System Itself** (`main.py`)
   - `get_dark_palette()` creates theme palettes
   - Not a bug - this IS the theme system

4. **Git Shell / Console Widget** (`pygitmerge/ui/console/console_widget.py`)
   - Fixed terminal theme (dark background, light text)
   - Reason: Terminals have a universal look that users expect
   - ANSI colors are optimized for dark backgrounds
   - Provides consistent terminal experience regardless of app theme

When adding exceptions, document them clearly in code comments:
```python
# NOTE: Intentionally theme-independent for consistent overlay appearance
self.setStyleSheet("background-color: rgba(0, 0, 0, 0.5);")
```

---

## 🧪 Testing Themes

### Manual Testing Checklist

1. **Open Settings** (Ctrl+,)
2. **Test each theme:**
   - System (auto-detect)
   - Light
   - Warm Light
   - Dark
   - Midnight

3. **Verify in each theme:**
   - All text is readable (good contrast)
   - Buttons are visible and clickable
   - Highlights stand out but aren't jarring
   - Backgrounds don't clash
   - No "invisible" elements

### Automated Testing

```bash
# Code quality checks
ruff check pygitmerge/ui/
black --check pygitmerge/ui/

# Search for potential issues
grep -r "QColor(" pygitmerge/ui/  # Find hardcoded colors
grep -r "setStyleSheet.*#[0-9a-f]" pygitmerge/ui/  # Find hex colors in styles
```

---

## 💡 Tips for New Developers

1. **Start with existing patterns**
   - Look at `proactive_hint.py` for QSS property usage
   - Look at `graph_delegate.py` for helper function usage
   - Look at `colors.py` for centralized color definitions

2. **When in doubt, use QSS**
   - QSS classes are the most maintainable approach
   - They automatically work with all themes
   - Easy to update globally

3. **Test early and often**
   - Switch themes frequently during development
   - Don't wait until the end to test theme compatibility

4. **Ask for examples**
   - Similar components likely already exist
   - Check how they handle theming
   - Follow the same pattern

---

## 📖 Related Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) - System architecture and design patterns

---

**Created**: 2026-02-06 (Extracted from Theme Consistency Refactoring Briefing)
**Maintainer**: Development Team
**Status**: Living Document - Update as theme system evolves
