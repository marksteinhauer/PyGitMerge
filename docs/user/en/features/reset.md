# Reset to Commit

**Reset** moves your current branch pointer to a different commit, effectively "undoing" commits. Depending on the mode, it can keep or discard your changes.

## Quick Reference

Reset is a powerful tool for rewriting history. Use it carefully, especially on shared branches.

## When to Use Reset

### Undo Recent Commits
You committed something by mistake or want to redo your last few commits. Reset lets you go back in time.

### Reorganize Commits
You have several small commits but want to combine them into one logical commit. Reset to before those commits, then create a single new commit.

### Discard Local Experiments
You tried something that didn't work out. Hard reset back to a known-good state.

### Clean Up Before Pushing
You have local commits that aren't ready to share. Reset to organize them better before pushing.

> **Warning:** Reset rewrites history. Never reset commits that you've already pushed to a shared branch (like `main` on GitHub), unless you coordinate with your team.

## Understanding Reset Modes

Reset has three modes that control what happens to your files:

| Mode | Branch Pointer | Staging Area | Working Directory |
|------|---------------|--------------|-------------------|
| **Soft** | Moves to target | Unchanged (keeps staged) | Unchanged (keeps files) |
| **Mixed** | Moves to target | Reset to target | Unchanged (keeps files) |
| **Hard** | Moves to target | Reset to target | Reset to target |

### Soft Reset
- **Moves** the branch pointer
- **Keeps** changes staged (ready to commit)
- **Use when:** You want to redo a commit with a better message or combine commits

**Example:**
```
Before:  C1 - C2 - C3 (HEAD)
After:   C1 (HEAD)
         Changes from C2 and C3 are staged
```

### Mixed Reset (Default)
- **Moves** the branch pointer
- **Unstages** changes (not ready to commit)
- **Keeps** files modified
- **Use when:** You want to redo commits and re-stage files selectively

**Example:**
```
Before:  C1 - C2 - C3 (HEAD)
After:   C1 (HEAD)
         Changes from C2 and C3 exist but are unstaged
```

### Hard Reset
- **Moves** the branch pointer
- **Discards** all changes
- **Resets** working directory to match the target commit
- **Use when:** You want to completely abandon changes and return to a clean state

**Example:**
```
Before:  C1 - C2 - C3 (HEAD)
After:   C1 (HEAD)
         Changes from C2 and C3 are gone forever
```

> **Danger:** Hard reset permanently deletes changes. Make sure you don't need them before proceeding.

## Performing a Reset

### From History View

1. Open the **History** tab
2. Find the commit you want to reset to
3. Right-click the commit
4. Select **Reset to This Commit**
5. Choose the reset mode:
   - **Soft** - Keep changes staged
   - **Mixed** - Keep changes unstaged (default)
   - **Hard** - Discard all changes
6. Confirm the operation

### Reset Confirmation

Before resetting, you'll see a confirmation dialog showing:
- Target commit hash and message
- Current commit hash and message
- Number of commits that will be "undone"
- Reset mode selected
- Warning if using hard reset

## Common Workflows

### Amend Multiple Commits

You want to combine the last 3 commits into one:

```
1. View history
2. Reset (soft) to 3 commits back
3. All changes are staged
4. Create single commit with combined changes
```

### Fix Commit Message

You made a typo in the last commit message:

```
1. Reset (soft) to parent commit
2. Changes remain staged
3. Commit again with corrected message
```

> **Note:** For just the last commit, use **Amend Last Commit** instead - it's simpler!

### Redo File Organization

You committed files but want to reorganize them:

```
1. Reset (mixed) to before the commits
2. Changes exist but are unstaged
3. Stage files in the desired groups
4. Create new commits with better organization
```

### Abandon Experimental Work

Your experiment failed and you want to start over:

```
1. Reset (hard) to before the experiment
2. Working directory is clean
3. Start fresh from known-good state
```

## Safety Checks

### Uncommitted Changes

If you have uncommitted changes when resetting:

- **Soft/Mixed:** Uncommitted changes are preserved (they merge with reset changes)
- **Hard:** You'll be warned that uncommitted changes will be lost

### Pushed Commits

PyGitMerge **warns you** if you're about to reset commits that have been pushed to a remote. This is dangerous because:

- Other team members may have based work on those commits
- You'll need to force-push to update the remote (risky!)
- It can cause confusion and merge conflicts for collaborators

**If you must reset pushed commits:**
1. Coordinate with your team first
2. Make sure no one else is working on the branch
3. After resetting, you'll need to force-push: `git push --force`

> **Best Practice:** Use `revert` instead of `reset` for commits that have been pushed. Revert creates new commits that undo changes, which is safer for collaboration.

## Recovering from Mistakes

### "I reset too far back!"

If you reset to the wrong commit, you can get back:

1. Open **History** view
2. Look for the commit you accidentally reset from (it's still in the repository)
3. Reset back to that commit
4. Or use `git reflog` in a terminal to find the commit SHA

Git keeps commits for about 30 days even after they're "removed" from the branch.

### "I hard reset and lost my changes!"

Unfortunately, if you hard reset and discard changes that weren't committed:
- **Uncommitted changes are lost forever** - they were never in Git's database
- **Committed changes can be recovered** - use reflog to find the old commit SHA

This is why the confirmation dialog strongly warns about hard reset.

## Reset vs. Other Operations

### Reset vs. Revert

| Operation | History | Safe for Pushed Commits | Use Case |
|-----------|---------|-------------------------|----------|
| **Reset** | Rewrites (removes commits) | No | Local work only |
| **Revert** | Adds new commit | Yes | Undo pushed commits |

**Reset** removes commits from history. **Revert** keeps all history and adds a new commit that undoes changes.

### Reset vs. Checkout

| Operation | Changes Branch | Changes Working Files | Use Case |
|-----------|---------------|----------------------|----------|
| **Reset** | Yes (moves branch pointer) | Optional (depends on mode) | Undo commits |
| **Checkout** | No (detached HEAD) | Yes | View old state |

**Reset** moves your branch. **Checkout** leaves your branch alone and just looks at old commits.

### Reset vs. Amend

| Operation | Commits Affected | Use Case |
|-----------|-----------------|----------|
| **Reset** | Multiple commits | Undo several commits |
| **Amend** | Last commit only | Fix most recent commit |

**Amend** is a shortcut for resetting one commit and recommitting. Use amend for the last commit, reset for multiple commits.

## Best Practices

### Always Check First
Before resetting, review:
- Which commits will be affected
- Whether those commits have been pushed
- What reset mode you need

### Use Soft for Commit Cleanup
Soft reset is the safest - it keeps all your work, just unstages commits.

### Avoid Hard Reset Unless Sure
Hard reset is destructive. Use it only when you're certain you want to discard changes.

### Don't Reset Shared Branches
Never reset `main`, `develop`, or any branch others are working on. Use `revert` instead.

### Create a Backup Branch
Before a major reset, create a backup branch:
```
1. Create branch "backup-before-reset" at current position
2. Perform reset
3. If something goes wrong, checkout backup branch
4. Delete backup branch when confident
```

## Troubleshooting

### "Cannot reset: You have uncommitted changes"

Your working directory has changes that would be lost by hard reset:
- Commit or stash your changes first
- Or use soft/mixed reset to preserve changes

### "Reset didn't undo the changes I expected"

Check which reset mode you used:
- Soft: Changes remain staged
- Mixed: Changes remain but are unstaged
- Hard: Changes are discarded

The files might still be modified if you used soft or mixed reset.

### "I reset but can't push now"

If you reset commits that were already pushed, Git rejects the push because:
- Your branch is now "behind" the remote
- This is a safety mechanism

To push anyway (coordinate with team first):
```bash
git push --force
```

> **Warning:** Force push can cause problems for collaborators. Use with caution!

## Keyboard Shortcuts

| Action | Shortcut |
|--------|----------|
| Reset (from History) | `Ctrl+Shift+R` on selected commit |

Configure additional shortcuts in [Settings](settings.md).

## Next Steps

- Learn about [revert](history.md#revert) for undoing pushed commits safely
- Understand [detached HEAD](checkout-commit.md) when exploring old commits
- Explore [stashing](stash.md) for temporarily saving uncommitted work
- Read about [commit best practices](../best-practices/commit-messages.md)
