# Stash

**Stash** lets you temporarily save uncommitted work without committing it. It's like a clipboard for your changes.

## Quick Reference

[📋 Quick Reference Card anzeigen](card:stash)

## When to Use Stash

### Switching Branches
You're working on a feature but need to quickly fix a bug on another branch. Stash your work, fix the bug, then restore your work.

### Pulling Updates
You have local changes but need to pull from remote. Stash, pull, then restore.

### Experimenting
Want to try something but keep your current work safe? Stash it first.

### Cleaning Up
Need a clean working directory temporarily? Stash everything.

## Stashing Changes

### Stash All Changes

1. **Git → Stash...** (`Ctrl+Shift+S`), or
2. Click the **Stash** button in the sidebar

All your modified files are saved to the stash and your working directory becomes clean.

### Stash with a Message

When stashing, you can add a description:
1. Choose **Stash with Message**
2. Enter a description like "WIP: user profile feature"
3. Click **Stash**

Messages help you remember what each stash contains.

### What Gets Stashed

By default:
- Modified tracked files ✓
- Staged changes ✓
- Untracked files ✗ (optional)
- Ignored files ✗

To include untracked files, check the "Include untracked" option.

## The Stash Panel

In the left sidebar, expand **Stashes** to see your saved stashes:

```
Stashes
├── stash@{0}: WIP: user profile feature
├── stash@{1}: Quick fix attempt
└── stash@{2}: Experimental changes
```

Most recent stash is at the top (index 0).

## Viewing Stash Contents

Before restoring, you can see what's in a stash:

1. Click on the stash in the panel
2. View the list of modified files
3. Click a file to see the diff

## Restoring Stashed Changes

### Apply (Keep Stash)

Restores the changes but keeps the stash for later:

1. Right-click the stash
2. Select **Apply**

Use this when you might need the same changes again.

### Pop (Apply and Delete)

Restores the changes and removes the stash:

1. Right-click the stash
2. Select **Pop**

Use this for normal "restore my work" scenarios.

### Differences

| Action | Restores Changes | Removes Stash |
|--------|------------------|---------------|
| Apply | Yes | No |
| Pop | Yes | Yes |

## Deleting Stashes

### Delete One Stash

1. Right-click the stash
2. Select **Delete**
3. Confirm

### Clear All Stashes

1. Right-click on **Stashes** header
2. Select **Clear All Stashes**
3. Confirm

> **Warning:** Deleted stashes cannot be recovered!

## Creating Branches from Stashes

If your stash has grown into something significant:

1. Right-click the stash
2. Select **Create Branch from Stash**
3. Enter a branch name
4. The stash is applied to the new branch

This is useful when you realize your "quick experiment" should be a proper feature branch.

## Stash Conflicts

When you apply or pop a stash, conflicts can occur if:
- The file was modified in both the stash and your current branch
- The stash was created on a different branch

Resolve conflicts just like merge conflicts - the Merge Editor will open.

## Common Workflows

### Quick Branch Switch

```
1. Working on feature...
2. Urgent bug report comes in
3. Stash (save current work)
4. Switch to main branch
5. Fix bug, commit
6. Switch back to feature branch
7. Pop stash (restore work)
8. Continue feature development
```

### Safe Pull

```
1. Have local changes
2. Stash changes
3. Pull from remote
4. Pop stash
5. Resolve any conflicts
```

### Try Something Risky

```
1. Stash current good state
2. Try risky experiment
3. If it works: Continue (optionally delete stash)
4. If it fails: Discard changes, pop stash
```

## Best Practices

### Add Messages
Always describe what you stashed. "WIP on login feature" is much better than the default "WIP on branch-name: commit-message".

### Don't Hoard Stashes
Stashes are temporary storage, not long-term. If you have many stashes, consider creating proper branches instead.

### Check Before Popping
View stash contents before restoring. Make sure you're applying the right one.

### Stash Frequently
When switching contexts, stash liberally. It's quick and reversible.

## Keyboard Shortcuts

Configure in Preferences, common defaults:

| Action | Description |
|--------|-------------|
| Stash | Save current changes to stash |
| Pop | Restore most recent stash |

## Troubleshooting

### "Cannot apply stash"
There may be conflicts between the stash and current state. Apply anyway and resolve conflicts.

### "No changes to stash"
Your working directory is clean. There's nothing to stash.

### "Stash is outdated"
The codebase has changed significantly since the stash. Consider creating a branch from the stash instead.

## Next Steps

- Learn about [branches](../concepts/branches.md) for longer-term work separation
- Understand the [changes view](changes-view.md) for committing instead of stashing
- Explore [keyboard shortcuts](../keyboard-shortcuts.md) for quick stashing
