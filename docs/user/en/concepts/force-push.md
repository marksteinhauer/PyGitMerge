# Force-Push and Upstream Rebase

## What is a Force-Push?

A **force-push** (`git push --force` or `git push -f`) is when someone overwrites the history of a remote branch with their own version, even if it means removing commits that were previously on the remote.

This typically happens when someone:
- Rebases their branch onto a newer version of main/master
- Amends commits that were already pushed
- Uses interactive rebase to squash, reorder, or edit commits

## Why is This a Problem?

When a colleague force-pushes a branch that you're also working on, your local branch becomes "orphaned":

```
Before force-push:
    Remote:  A → B → C → D
    Local:   A → B → C → D → E (your work)

After colleague's force-push:
    Remote:  A → B' → C' → D' (rebased commits - different SHAs!)
    Local:   A → B → C → D → E (still based on OLD commits B, C, D)
```

Your commit E is based on commit D, but D no longer exists on the remote! Git sees this as "branches have diverged" but doesn't explain why.

## How PyGitMerge Detects This

PyGitMerge automatically detects upstream rebases by checking:

1. If your local branch has diverged from the remote (commits ahead AND behind)
2. If the parent commits of your local commits still exist in the remote history
3. If they don't exist → upstream was rebased/force-pushed

When detected, PyGitMerge shows you:
- A clear explanation of what happened
- Which of your local commits are affected
- What new commits are on the remote
- Safe options to resolve the situation

## Resolution Options

When PyGitMerge detects an upstream rebase, you have three options:

### 1. Accept Remote Version

**Best for:** When you have no important local work, or your changes are already included in the rebased commits.

**What it does:** Resets your local branch to match the remote exactly.

**Warning:** This will discard any local commits you have that aren't on the remote!

### 2. Rebase Local Commits onto Remote

**Best for:** When you have local commits you want to keep and apply on top of the new remote state.

**What it does:** Re-applies your local commits on top of the new remote commits, creating new commit SHAs.

**Note:** This may require conflict resolution if your changes overlap with the rebased commits.

### 3. Create Backup, then Accept Remote (Safest)

**Best for:** When you're unsure what to do, or want to preserve your work for later review.

**What it does:**
1. Creates a backup branch (e.g., `feature-x-backup-2024-02-14`)
2. Resets your local branch to match the remote

You can then review the backup branch and cherry-pick any commits you need.

## Automatic Backup Option

PyGitMerge offers an "Automatically create backup" checkbox (enabled by default) that creates a backup branch before any resolution action. This provides a safety net in case you need to recover your original state.

## Best Practices to Avoid Force-Push Issues

### As a Team Member:
1. **Communicate:** Let teammates know before force-pushing a shared branch
2. **Pull first:** Always pull latest changes before rebasing
3. **Use feature branches:** Keep force-pushes limited to personal feature branches

### As a Reviewer/Maintainer:
1. **Use merge commits** instead of squash-and-merge for shared branches
2. **Consider protected branches** that prevent force-push
3. **Document team workflows** around rebasing and force-pushing

## Common Scenarios

### Scenario 1: Colleague Rebased to Update from Main

Your colleague rebased their feature branch onto the latest main branch and force-pushed. Your local commits are still based on the old version.

**Recommended:** Rebase your local commits onto the new remote, or create a backup first if you're unsure.

### Scenario 2: Code Review Resulted in Squashed Commits

The branch was squashed as part of code review. The content is the same, but commit structure changed.

**Recommended:** Accept remote version (your changes are already there, just combined).

### Scenario 3: Colleague Accidentally Force-Pushed Wrong Branch

Someone force-pushed by mistake and your work might be lost.

**Recommended:** Create backup, then accept remote. Your backup branch preserves your work for recovery.

## Technical Details

The detection algorithm checks if the parent commits of your local commits exist in the remote's history by:

1. Getting the list of commits that are "ahead" (local commits not on remote)
2. For each local commit, checking if its parent commit(s) are reachable from the remote HEAD
3. If a parent is not reachable, the upstream was likely rebased

This catches the common case where commits were rewritten with different SHAs, even if the content is similar.

## See Also

- [Rebasing](rebasing.md) - Understanding git rebase
- [Branches](branches.md) - Working with branches
- [Remotes](remotes.md) - Understanding remote repositories
