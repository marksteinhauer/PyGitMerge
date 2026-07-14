# Branch Management

The **Branch Panel** in the left sidebar gives you full control over your repository's branches.

---

## The Feature Branch Workflow

Before diving into the details, here's the big picture: This is how most developers work with branches.

[📋 Quick Reference Card anzeigen](card:feature-branch)

## The Branch Panel

### Local Branches
Branches on your computer. You can create, switch, rename, and delete these.

### Remote Branches
Branches on the remote server (like GitHub). These are read-only references showing what exists on the remote.

### Current Branch
Highlighted with a bold font and/or icon. This is the branch your commits will go to.

## Switching Branches

To change which branch you're working on:

1. **Double-click** the branch name, or
2. **Right-click** → **Checkout**

Your files will update to match the selected branch's content.

### If You Have Uncommitted Changes

Git needs a clean working directory to switch branches. You'll be prompted to:

- **Commit** - Save your changes first
- **Stash** - Temporarily store changes
- **Discard** - Throw away changes (careful!)

## Creating Branches

### From Current Branch

1. Click the **+ New Branch** button
2. Enter a descriptive name
3. Click **Create**

The new branch starts from your current position and becomes the active branch.

### From Another Branch

1. Right-click the branch you want to branch from
2. Select **Create Branch From Here**
3. Enter the name
4. Click **Create**

### Branch Naming Tips

Use prefixes to categorize branches:
- `feature/user-authentication`
- `bugfix/login-crash`
- `hotfix/security-patch`
- `experiment/new-algorithm`

Avoid spaces and special characters. Use hyphens or underscores.

## Renaming Branches

### Local Branch Only

1. Right-click the branch
2. Select **Rename**
3. Enter the new name
4. Press Enter

### Rename with Remote Update

When renaming a branch that has been pushed to a remote:

1. Right-click the branch
2. Select **Rename**
3. Enter the new name
4. Check **Also rename on remote** to update the remote branch
5. Press Enter

This will:
- Rename the local branch
- Push the new branch name to the remote
- Delete the old branch name from the remote
- Update the tracking reference

> **Note:** Other team members will need to update their local references after a remote rename.

## Deleting Branches

### Local Branches

1. Switch to a different branch first
2. Right-click the branch to delete
3. Select **Delete Branch**
4. Confirm deletion

### Remote Branches

1. Right-click the remote branch
2. Select **Delete Remote Branch**
3. Confirm (this affects the server!)

### Merged vs. Unmerged

Git warns you if you try to delete an unmerged branch (one whose changes haven't been merged into another branch). This prevents accidental data loss.

## Merging Branches

To merge another branch into your current branch:

1. Make sure you're on the target branch (e.g., `main`)
2. Right-click the branch you want to merge
3. Select **Merge into [current branch]**

If there are conflicts, the [Merge Editor](merge-editor.md) will open.

## Tracking Remote Branches

When a local branch tracks a remote branch, Git knows:
- Where to push your commits
- Where to pull updates from

### Viewing Tracking Status

The branch panel shows tracking information:
- ↑2 - You have 2 commits to push (ahead)
- ↓3 - Remote has 3 commits you don't have (behind)
- ↑2↓3 - Both (you'll need to pull and merge)
- **No indicator** - Branch is not tracking a remote

The upstream branch name is shown in grey next to the local branch name (e.g., `main → origin/main`).

### Setting Up Tracking

For new branches, tracking is set up automatically when you first push.

To manually set or change the upstream:

1. Right-click the local branch
2. Select **Set Upstream**
3. Choose the remote branch to track

### Removing Tracking

To stop tracking a remote branch:

1. Right-click the local branch
2. Select **Unset Upstream**

The branch will remain local-only until you set up tracking again.

### Publishing a Local Branch

To push a local-only branch to the remote:

1. Right-click the branch
2. Select **Publish Branch**
3. The branch is pushed and tracking is set up automatically

## Branch Operations Menu

Right-click any branch for available actions:

| Action | Description |
|--------|-------------|
| **Checkout** | Switch to this branch |
| **Merge into...** | Merge this branch into current |
| **Rebase onto...** | Rebase current branch onto this |
| **Create Branch** | Create new branch from here |
| **Rename** | Change branch name (with remote option) |
| **Delete** | Remove the branch |
| **Push** | Push this branch to remote |
| **Publish Branch** | Push local branch and set up tracking |
| **Set Upstream** | Set or change the tracked remote branch |
| **Unset Upstream** | Stop tracking a remote branch |
| **Copy Name** | Copy branch name to clipboard |

## Filtering Branches

If you have many branches:
- Use the search box to filter by name
- Toggle visibility of remote branches
- Sort by name or last commit date

## Best Practices

### Keep Branches Short-Lived
Finish features quickly and merge them. Long-running branches diverge and become hard to merge.

### Delete Merged Branches
Once merged, delete feature branches to keep the list manageable.

### Pull Before Creating Branches
Start new branches from the latest version of `main` to minimize future conflicts.

### Use Descriptive Names
Future you will thank present you. `feature/user-profile-avatar-upload` is better than `branch3`.

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Enter` | Switch to selected branch |
| `Delete` | Delete selected branch |
| `F2` | Rename selected branch |

---

## Next Steps

- Learn about [merging](../concepts/merging.md) branches together
- Handle [conflicts](../concepts/conflicts.md) when they occur
- Explore [stashing](stash.md) for temporary work storage
