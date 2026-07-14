# Merging

**Merging** combines the work from two branches into one. It's how you integrate completed features back into your main branch.

## When to Merge

- A feature is complete and tested
- A bug fix is ready to deploy
- You want to get updates from the main branch into your feature branch

## How Merging Works

### Fast-Forward Merge
When the target branch hasn't changed since you branched off, Git simply moves the pointer forward. No actual "merge" is needed.

```
Before:
main:     A---B
               \
feature:        C---D

After (fast-forward):
main:     A---B---C---D
```

### Three-Way Merge
When both branches have new commits, Git creates a new "merge commit" that combines both histories.

```
Before:
main:     A---B---E
               \
feature:        C---D

After (merge commit M):
main:     A---B---E---M
               \     /
feature:        C---D
```

## Merging in PyGitMerge

### Merging a Branch into Current

1. **Switch to the target branch** (usually `main`)
   - Double-click on `main` in the sidebar

2. **Start the merge**
   - Right-click the branch you want to merge
   - Select **Merge into [current branch]**

   Or use: **Git → Merge...**

3. **Review the result**
   - If successful, a merge commit is created
   - If there are conflicts, the [Merge Editor](../features/merge-editor.md) opens

### What Happens After Merging

- All commits from the source branch are now part of the target branch
- The source branch still exists (delete it if you're done with it)
- The history shows where the branches diverged and merged

## Merge Conflicts

Sometimes Git can't automatically combine changes - this is called a **conflict**. This happens when:

- Both branches modified the same lines in a file
- One branch deleted a file the other modified
- Both branches added a file with the same name but different content

See [Resolving Conflicts](conflicts.md) for how to handle these situations.

## Merge Strategies

### Merge Commit (Default)
Creates a merge commit that shows the full history of both branches. Best for preserving history of feature development.

### Squash and Merge
Combines all commits from the feature branch into a single commit on the target branch. Cleaner history, but loses individual commit details.

### Rebase and Merge
Replays commits from the feature branch on top of the target. Creates a linear history but rewrites commit hashes.

## Best Practices

### Merge Often
Frequently merge `main` into your feature branch. This catches conflicts early when they're easier to resolve.

### Test Before Merging
Make sure your feature branch works correctly before merging into main.

### Pull Before Merging
Before merging into `main`, pull the latest changes from the remote to ensure you have the current version.

### Write Good Merge Commit Messages
Default messages like "Merge branch 'feature'" are fine, but you can add context about what the feature does.

## Undoing a Merge

### Before Pushing
If you haven't pushed the merge yet:
- Right-click the merge commit → **Revert** to undo the merge commit
- Your branches return to their pre-merge state

### After Pushing
If you've already pushed, you'll need to:
1. Create a new commit that reverts the merge changes
2. Or discuss with your team about the safest approach

> **Warning:** Never force-push to shared branches unless you know what you're doing.

## Next Steps

- Learn to [resolve conflicts](conflicts.md) when they occur
- Explore the [Merge Editor](../features/merge-editor.md) for visual conflict resolution
- Understand [remote repositories](remotes.md) and pushing merged changes
