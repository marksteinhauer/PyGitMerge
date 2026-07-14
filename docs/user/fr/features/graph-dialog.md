# Git Graph Dialog

Le **Git Graph Dialog** provides un interactive, full-featured visualization de votre dépôt's commit historique. It offers advanced filtering, export capabilities, et detailed commit inspection beyond what le standard Historique View provides.

## Opening le Graph Dialog

1. Switch à le **Historique** onglet dans le fenêtre principale
2. Cliquez le **Show Graph** button dans le toolbar

Un nouveau dialog fenêtre opens avec un interactive graph visualization.

## Overview

Le Graph Dialog presents votre Git historique as un interactive canvas où:

- **Commit nodes** show each commit avec its message et metadata
- **Graph lines** connect commits à their parents, visualizing branche structure
- **GitFlow icons** identify branche types at un glance (main, develop, feature, hotfix, release, bugfix)
- **Colors** distinguish different branches et merge patterns
- **Story groups** organize related commits from feature branches

## Interactive Navigation

### Pan et Zoom

Navigate through large commit histories easily:

| Action | Method |
|--------|--------|
| **Pan** | Middle-click drag ou click-et-drag le canvas |
| **Zoom In** | `Ctrl` + Mouse wheel up |
| **Zoom Out** | `Ctrl` + Mouse wheel down |
| **Reset View** | Cliquez le "Reset Zoom" button dans le toolbar |

### View Modes

Switch entre different visualization modes:

- **Standard View** - Traditional Git graph avec all commits
- **Story View** - Groups commits by feature branches pour better organization

Use le view mode toggle dans le toolbar à basculer.

## Commit Information

### Viewing Commit Details

**Double-click** any commit à open le **Commit Details Dialog** affichant:

- Full commit message
- Author name et email
- Commit date et time
- Full et abbreviated SHA hash
- Parent commit(s)
- List de changed fichiers avec status (Added, Modified, Deleted, Renamed)

From le Commit Details Dialog, vous can:
- **View Fichier** - Voir fichier content at ce commit
- **Compare Fichier** - View side-by-side diff pour modifié fichiers

### Context Menu Actions

**Right-click** any commit à accès these Git operations:

| Action | Description | Status |
|--------|-------------|--------|
| **View Details** | Open Commit Details Dialog | ✅ Available |
| **Create Branche** | Create un nouveau branche starting from ce commit | ✅ Available |
| **Create Tag** | Tag ce commit avec un version label | ✅ Available |
| **Cherry-Pick** | Apply ce commit's modifications à votre actuel branche | ✅ Available |
| **Revert** | Create un nouveau commit ce undoes these modifications | ✅ Available |
| **Checkout** | Switch votre working directory à ce commit (detached HEAD) | ✅ Available |
| **Copy SHA** | Copy le commit hash à clipboard | ✅ Available |
| **Reset à Here** | Move le actuel branche à ce commit (soft/mixed/hard) | 🔮 Planned |
| **Push up à...** | Push ce commit et all earlier ones à distant | 🔮 Planned |
| **Compare avec Working Tree** | Voir how ce commit differs from votre actuel fichiers | 🔮 Planned |

**Note**: Les fonctionnalités marquées "🔮 Planned" sont documentées pour une implémentation future.

## GitFlow Branche Visualization

Le graph automatically detects et labels GitFlow branches avec icons:

| Icon | Branche Type | Patterns |
|------|-------------|----------|
| ⭐ | **Main** | `main`, `master` |
| 🔧 | **Develop** | `develop`, `dev` |
| ✨ | **Feature** | `feature/*` |
| 🔥 | **Hotfix** | `hotfix/*` |
| 🚀 | **Release** | `release/*` |
| 🐛 | **Bugfix** | `bugfix/*`, `fix/*` |

These icons appear next à branche names et help vous quickly understand votre dépôt's workflow structure.

### Distant Branche Indicators

Branches ce exist sur distant dépôts show additional indicators à help vous track synchronization status.

## Filtering le Graph

Le filtre toolbar at le top provides powerful ways à focus sur specific commits.

### Search Filter

Search through commit messages et authors:

1. Type dans le **recherche box** at le top
2. Results update as vous type (live filtering)
3. Matches sont highlighted dans le commit message et author fields

**Keyboard Shortcuts:**
- `/` - Focus recherche input
- `Ctrl+F` - Focus recherche input (standard Find shortcut)

### Branche Type Filter

Show only commits from specific branche types:

1. Cliquez le **Branche Type** dropdown
2. Sélectionnez un type: All, Main, Develop, Feature, Hotfix, Release, Bugfix, Other
3. Only commits from matching branches sont shown

Ce est especially useful pour:
- Reviewing only feature travail
- Tracking hotfixes
- Understanding main branche progression

### Merges Only

Show only merge commits:

1. Check le **"Show only merges"** checkbox
2. Le graph displays only commits avec multiple parents

Use ce à:
- Voir when branches were integrated
- Understand merge patterns
- Track feature completion milestones

### Date Range Filter

Filter commits by date:

1. Cliquez le **From Date** field et select un start date (ou leave as "Any")
2. Cliquez le **To Date** field et select un end date (ou leave as "Any")
3. Only commits within le range sont shown

Perfect pour:
- Reviewing un specific sprint ou release period
- Analyzing recent modifications
- Historical audits

### Clear All Filters

Cliquez le **Clear Filters** button à reset all filters à their defaults et show all commits again.

### Filter Behavior

- All filters travail together (AND logic)
- Filtered commits sont **compacted** - no large gaps appear dans le graph
- Canvas height adjusts automatically when filters change
- Filters persist until vous clear them ou close le dialog

## Exporting le Graph

Le Export menu (next à le filtre toolbar) provides several ways à share le graph visualization.

### Export as PNG

Save le entire graph as un PNG image fichier:

1. Cliquez **Export** → **Export as PNG...**
2. Choose un fichier location et name
3. Le complete canvas est saved (not just le visible portion)

**Keyboard Shortcut:** `Ctrl+E`

Le exported PNG includes:
- All visible commits (respects actuel filters)
- Full graph lines et branche structure
- Commit messages et metadata
- GitFlow icons
- Current zoom level

### Copy à Clipboard

Copy le graph image directly à votre clipboard:

1. Cliquez **Export** → **Copy à Clipboard**
2. Le graph est copied as un image
3. Paste into any application (Slack, email, documents, image editors)

**Keyboard Shortcut:** `Ctrl+Shift+C`

Perfect pour:
- Quick sharing dans team chats
- Including dans documentation
- Adding à presentations

### SVG Export

**Note:** SVG export est not yet implemented. Selecting ce option affiche un informative message about le feature's status.

SVG export est planned pour un future release et would provide:
- Scalable vector graphics
- Text-searchable commit messages
- Smaller fichier sizes pour large graphs

## Performance

Le Graph Dialog est optimized pour large dépôts:

- **Virtualized rendering** - Only visible commits sont drawn
- **Smooth scrolling** - 40-50x performance improvement over previous versions
- **Efficient filtering** - Instant updates when filters change
- **Smart canvas sizing** - Memory-efficient even avec thousands de commits

Tested avec dépôts containing 1000+ commits avec excellent performance.

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `/` | Focus recherche input |
| `Ctrl+F` | Focus recherche input (alternative) |
| `Ctrl+E` | Export graph as PNG |
| `Ctrl+Shift+C` | Copy graph à clipboard |
| `Ctrl` + Mouse Wheel | Zoom dans/out |
| `Escape` | Close dialog |

**Note:** Pressing `Enter` dans le recherche box does **not** close le dialog (by design).

## Theme Support

Le Graph Dialog respects votre PyGitMerge theme setting:

- **Light Theme** - Clean, bright interface
- **Dark Theme** - Easy sur le eyes pour night travail
- **Midnight Theme** - Deep dark blue tones
- **Warm Light Theme** - Soft, warm colors

Le filtre toolbar, graph colors, et all UI elements adapt automatically.

## Tips et Best Practices

### Understanding Complex Histories

- Use **Story View** à group related feature travail
- Enable **"Show only merges"** à voir integration points
- Filter by **date range** à focus sur un specific period
- Search pour **author names** à track individual contributions

### Working avec Large Dépôts

- Use filters à reduce visual complexity
- Export filtered views pour documentation
- Zoom out à voir overall structure, zoom dans pour details
- Use branche type filters à isolate specific workflows

### Collaborative Workflows

- Export graphs à document merge strategies
- Copy à clipboard pour quick team discussions
- Use context menu à create branches from specific commits
- Cherry-pick commits across branches visually

### Documentation et Reporting

1. Apply filters à show relevant commits
2. Adjust zoom à fit le important portion
3. Export as PNG ou copy à clipboard
4. Include dans reports, wikis, ou presentations

### Troubleshooting Merge Issues

1. Use **"Show only merges"** filtre
2. Right-click problematic merge → **View Details**
3. Review changed fichiers et conflicts
4. *(Planned: Compare avec Working Tree à understand impact)*

## Common Workflows

### Review Recent Feature Work

1. Open Graph Dialog
2. Set **Branche Type** à "Feature"
3. Set **From Date** à sprint start date
4. Review all feature commits dans isolation

### Document un Release

1. Filter à le release time period
2. Enable **"Show only merges"** à voir integrated features
3. Export as PNG
4. Include dans release notes

### Investigate un Bug

1. Search pour keywords from le bug report
2. Identify le commit ce introduced le issue
3. Right-click → **Cherry-Pick** à apply fix à other branches
4. Or **Revert** à undo le problematic commit

### Understand Branche Structure

1. Switch à **Story View**
2. Voir how feature branches relate à develop/main
3. Identify merge patterns
4. Plan future branche strategy

## Integration avec Historique View

Le Graph Dialog complements le standard Historique View:

- **Historique View** - Quick browsing, inline graph, integrated avec fenêtre principale
- **Graph Dialog** - Full-featured, exportable, advanced filtering, dedicated fenêtre

Use whichever fits votre actuel task:
- Quick checks → Historique View
- Deep analysis → Graph Dialog
- Sharing/Documentation → Graph Dialog avec Export

## Next Steps

- Explore [Historique View](history.md) pour inline commit browsing
- Learn about [branches](../concepts/branches.md) et Git workflows
- Use [Merge Editor](merge-editor.md) when conflicts arise
- Read about [GitFlow](../best-practices/workflows/gitflow.md) à understand branche patterns

---

Le Graph Dialog turns votre Git historique into un powerful visual tool pour understanding, documenting, et managing votre dépôt's evolution.
