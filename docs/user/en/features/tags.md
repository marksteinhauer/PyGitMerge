# Tags

Tags are named references to specific commits, typically used to mark release versions like `v1.0.0` or `v2.3.1`.

## The Tags Section

The **Branch Panel** includes a dedicated **Tags** section below the branches list. Tags are displayed with their name and the commit they point to.

### Tag Types

| Type | Description | Icon |
|------|-------------|------|
| **Lightweight** | Simple pointer to a commit | Tag icon |
| **Annotated** | Includes message, author, and date | Tag icon with star |

Annotated tags are recommended for releases as they contain more metadata.

## Viewing Tags

Tags appear in the lower portion of the Branch Panel:

- **Tag name** (e.g., `v1.0.0`)
- **Short SHA** of the commit it points to
- **Annotated indicator** for tags with messages

Tags are sorted by commit date (newest first), not alphabetically. This ensures that the most recent releases appear at the top of the list.

### Tag Details

Right-click a tag and select **View Details** to see:
- Full commit SHA
- Tag message (for annotated tags)
- Tagger name and date
- Associated commit information

## Creating Tags

### From the Tags Section

1. Right-click in the Tags section
2. Select **Create Tag...**
3. Enter the tag name
4. Optionally add a message (creates annotated tag)
5. Click **Create**

### Tag Naming Conventions

Common patterns:
- `v1.0.0` - Semantic versioning
- `v1.0.0-beta` - Pre-release
- `release-2024-01` - Date-based releases

## Tag Operations

### Checkout Tag

1. Right-click the tag
2. Select **Checkout**

This puts your repository in "detached HEAD" state - you're not on any branch. This is useful for:
- Testing old releases
- Building specific versions
- Reviewing historical code

> **Note:** Commits made in detached HEAD state may be lost. Create a branch if you need to make changes.

### Delete Tag

**Delete Local Only:**
1. Right-click the tag
2. Select **Delete**
3. Confirm deletion

**Delete from Remote:**
1. Right-click the tag
2. Select **Delete from Remote**
3. Confirm deletion

This removes the tag from the remote server. Other team members will still have the tag locally until they prune their references.

### Create Branch from Tag

1. Right-click the tag
2. Select **Create Branch from Here**
3. Enter branch name
4. Click **Create**

Useful for:
- Creating hotfix branches from releases
- Starting new features from a known state

### Copy Tag Name

Right-click → **Copy** to copy the tag name to clipboard.

## Pushing Tags

Tags are not automatically pushed with regular pushes. To share tags:

### Push Single Tag

1. Right-click the tag
2. Select **Push to Remote**

### Push All Tags

Use the Git Commands Panel:
1. Expand the panel (bottom of window)
2. Run `git push --tags`

## Context Menu Actions

| Action | Description |
|--------|-------------|
| **Checkout** | Switch to this tag (detached HEAD) |
| **View Details** | Show tag information |
| **Create Branch from Here** | Start a new branch at this tag |
| **Copy** | Copy tag name to clipboard |
| **Delete** | Remove the tag locally |
| **Delete from Remote** | Remove the tag from the remote server |
| **Push to Remote** | Push this tag to the remote |
| **Create Tag...** | Create a new tag |

## Best Practices

### Use Annotated Tags for Releases

```
Tag: v1.0.0
Message: "Release 1.0.0 - Initial stable release"
```

Annotated tags preserve who created the tag and when.

### Follow Semantic Versioning

- `MAJOR.MINOR.PATCH` (e.g., `v2.1.3`)
- Increment MAJOR for breaking changes
- Increment MINOR for new features
- Increment PATCH for bug fixes

### Tag After Merging to Main

Create release tags on your main branch after all features for that release are merged.

### Don't Move Tags

Once a tag is pushed, treat it as immutable. If you need to fix a release, create a new version (e.g., `v1.0.1`).

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Enter` | Checkout selected tag |
| `Delete` | Delete selected tag |

## Detached HEAD State

When you checkout a tag, you enter "detached HEAD" state:

- You're not on any branch
- The status bar shows the tag name or commit SHA
- Commits made here are "orphaned" unless you create a branch

### Returning to Normal

To leave detached HEAD:
1. Checkout any branch
2. Or create a new branch from your current position

## Next Steps

- Learn about [branches](branches.md) for ongoing work
- Explore [remote operations](remote-operations.md) for pushing tags
- Read about [commits](../concepts/commits.md) and versioning
