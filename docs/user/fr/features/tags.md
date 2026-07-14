# Tags

Tags sont named references à specific commits, typically used à mark release versions like `v1.0.0` ou `v2.3.1`.

## Le Tags Section

Le **Branche Panneau** includes un dedicated **Tags** section below le branches list. Tags sont displayed avec their name et le commit they point à.

### Tag Types

| Type | Description | Icon |
|------|-------------|------|
| **Lightweight** | Simple pointer à un commit | Tag icon |
| **Annotated** | Includes message, author, et date | Tag icon avec star |

Annotated tags sont recommended pour releases as they contain more metadata.

## Viewing Tags

Tags appear dans le lower portion de le Branche Panneau:

- **Tag name** (e.g., `v1.0.0`)
- **Short SHA** de le commit it points à
- **Annotated indicator** pour tags avec messages

Tags sont sorted by commit date (newest premier), not alphabetically. Ce ensures ce le most recent releases appear at le top de le list.

### Tag Details

Right-click un tag et select **View Details** à voir:
- Full commit SHA
- Tag message (pour annotated tags)
- Tagger name et date
- Associated commit information

## Creating Tags

### From le Tags Section

1. Right-click dans le Tags section
2. Sélectionnez **Create Tag...**
3. Enter le tag name
4. Optionally add un message (crée annotated tag)
5. Cliquez **Create**

### Tag Naming Conventions

Common patterns:
- `v1.0.0` - Semantic versioning
- `v1.0.0-beta` - Pre-release
- `release-2024-01` - Date-based releases

## Tag Operations

### Checkout Tag

1. Right-click le tag
2. Sélectionnez **Checkout**

Ce puts votre dépôt dans "detached HEAD" état - vous're not sur any branche. Ce est useful pour:
- Testing old releases
- Building specific versions
- Reviewing historical code

> **Note:** Commits made dans detached HEAD état may be lost. Create un branche if vous need à make modifications.

### Delete Tag

**Delete Local Only:**
1. Right-click le tag
2. Sélectionnez **Delete**
3. Confirm deletion

**Delete from Distant:**
1. Right-click le tag
2. Sélectionnez **Delete from Distant**
3. Confirm deletion

Ce removes le tag from le distant server. Other team members va still have le tag locally until they prune their references.

### Create Branche from Tag

1. Right-click le tag
2. Sélectionnez **Create Branche from Here**
3. Enter branche name
4. Cliquez **Create**

Useful pour:
- Creating hotfix branches from releases
- Starting nouveau features from un known état

### Copy Tag Name

Right-click → **Copy** à copy le tag name à clipboard.

## Pushing Tags

Tags sont not automatically pushed avec regular pushes. To share tags:

### Push Single Tag

1. Right-click le tag
2. Sélectionnez **Push à Distant**

### Push All Tags

Use le Commandes Git Panneau:
1. Expand le panneau (bottom de fenêtre)
2. Run `git push --tags`

## Context Menu Actions

| Action | Description |
|--------|-------------|
| **Checkout** | Switch à ce tag (detached HEAD) |
| **View Details** | Show tag information |
| **Create Branche from Here** | Start un nouveau branche at ce tag |
| **Copy** | Copy tag name à clipboard |
| **Delete** | Remove le tag locally |
| **Delete from Distant** | Remove le tag from le distant server |
| **Push à Distant** | Push ce tag à le distant |
| **Create Tag...** | Create un nouveau tag |

## Best Practices

### Use Annotated Tags pour Releases

```
Tag: v1.0.0
Message: "Release 1.0.0 - Initial stable release"
```

Annotated tags preserve who created le tag et when.

### Follow Semantic Versioning

- `MAJOR.MINOR.PATCH` (e.g., `v2.1.3`)
- Increment MAJOR pour breaking modifications
- Increment MINOR pour nouveau features
- Increment PATCH pour bug fixes

### Tag After Merging à Main

Create release tags sur votre main branche after all features pour ce release sont merged.

### Don't Move Tags

Once un tag est pushed, treat it as immutable. If vous need à fix un release, create un nouveau version (e.g., `v1.0.1`).

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Enter` | Checkout selected tag |
| `Delete` | Delete selected tag |

## Detached HEAD State

When vous checkout un tag, vous enter "detached HEAD" état:

- You're not sur any branche
- Le status bar affiche le tag name ou commit SHA
- Commits made here sont "orphaned" unless vous create un branche

### Returning à Normal

To leave detached HEAD:
1. Checkout any branche
2. Or create un nouveau branche from votre actuel position

## Next Steps

- Learn about [branches](branches.md) pour ongoing travail
- Explore [distant operations](remote-operations.md) pour pushing tags
- Read about [commits](../concepts/commits.md) et versioning
