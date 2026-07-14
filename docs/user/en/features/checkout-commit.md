# Checkout Commit (Detached HEAD)

**Checkout Commit** lets you view your repository at any point in history. Your files update to match an old commit, allowing you to explore, test, or create branches from past states.

## Quick Reference

When you checkout a commit (instead of a branch), you enter **detached HEAD** state - a special mode for viewing history.

## When to Use Checkout Commit

### Explore Old Code
You want to see how a feature worked in a previous version, or review code before a major refactor.

### Test a Past State
Verify if a bug existed in an older version, or test if a feature worked before recent changes.

### Create Branch from Past
Start a new branch from a specific point in history, perhaps to create a bugfix for an older release.

### Investigate Issues
Find when a bug was introduced by checking out commits and testing at each point (bisecting).

### Compare Implementations
Switch between different commits to compare how something was implemented at different times.

## Understanding Detached HEAD

### Normal State (On a Branch)
```
main ──> C1 ── C2 ── C3
                      ↑
                    HEAD points to branch
```

When you're on a branch, HEAD points to the branch, and commits advance the branch forward.

### Detached HEAD State
```
main ──> C1 ── C2 ── C3
         ↑
       HEAD points directly to commit
```

When you checkout a specific commit, HEAD points directly to that commit instead of a branch. You're in "detached HEAD" state.

### What This Means

**You can:**
- View files as they were at that commit
- Run and test the old code
- Create new branches from this point
- Look around safely without affecting any branches

**But:**
- If you make commits, they won't belong to any branch
- Those commits can be lost if you don't create a branch
- You're not "on" any branch - you're at a specific point in time

## Checking Out a Commit

### From History View

1. Open the **History** tab
2. Find the commit you want to view
3. Right-click the commit
4. Select **Checkout Commit**
5. Confirm if you have uncommitted changes

Your files now match that commit's state.

### Visual Indicator

When in detached HEAD:
- The branch panel shows **"HEAD detached at [commit-hash]"**
- The status bar displays the detached state
- The current branch indicator shows the commit hash instead of a branch name

## Working in Detached HEAD

### Safe Activities

**Viewing and Testing**
- Read source files
- Run the application
- Run tests
- Check if a feature exists
- Verify if a bug is present

These are completely safe - you're just looking around.

### Making Changes

**If you want to make changes:**

1. **Create a branch first** before committing:
   ```
   Right-click current commit → Create Branch
   ```

2. **Or** make changes and commits, then create a branch before switching away:
   ```
   After committing, create branch: Git → Create Branch
   ```

**Why?** Commits made in detached HEAD aren't on any branch. If you switch away without creating a branch, those commits become unreachable and will be garbage-collected (deleted) after ~30 days.

## Returning to a Branch

### Checkout Any Branch

1. Open the **Branches** panel
2. Double-click any branch (usually `main`)
3. Your files update to that branch's latest commit
4. You're no longer in detached HEAD

### If You Made Commits

If you made commits while in detached HEAD:

**Option 1: Create a Branch**
```
1. Before leaving detached HEAD
2. Git → Create Branch or right-click in branch panel
3. Name the branch (e.g., "experiment-results")
4. The branch is created at your current position
5. Your commits are now saved on that branch
```

**Option 2: Merge into Existing Branch**
```
1. Note the commit hash (shown in status bar)
2. Checkout target branch (e.g., main)
3. Git → Cherry-Pick → Enter the commit hash
4. The changes are applied to your branch
```

**Option 3: Discard the Commits**
```
1. Simply checkout any branch
2. Git warns: "You are leaving detached HEAD with uncommitted work"
3. Confirm to discard
4. The commits are abandoned (but recoverable via reflog for ~30 days)
```

## Creating a Branch from a Commit

This is one of the most useful applications of checkout commit.

### Workflow

1. **Find the commit** in History view
2. **Checkout the commit**
3. **Create a new branch** from this point:
   ```
   Right-click in branch panel → Create Branch
   Enter name: "hotfix-v2.0" or "feature-from-old-base"
   ```
4. **Make your changes** on the new branch
5. **Commit normally** - you're now on a regular branch

### Use Cases

**Hotfix for Old Release**
```
1. Checkout the v2.0 release commit
2. Create branch "hotfix-2.0.1"
3. Fix the bug
4. Commit and tag as v2.0.1
5. Cherry-pick fix to main if needed
```

**Feature Based on Old Code**
```
1. Checkout commit before major refactor
2. Create branch "feature-old-api"
3. Implement feature using old architecture
4. Merge or keep separate for legacy support
```

## Safety and Uncommitted Changes

### Uncommitted Changes Warning

If you try to checkout a commit while you have uncommitted changes:

**If changes would be overwritten:**
- Git prevents the checkout
- Warning: "Your local changes would be overwritten"
- You must **commit**, **stash**, or **discard** changes first

**If changes don't conflict:**
- Checkout succeeds
- Your uncommitted changes come with you
- They appear as modifications at the old commit

### Best Practice

Before checking out commits:
1. **Commit** your changes, or
2. **Stash** your changes, or
3. **Make sure working directory is clean**

This prevents confusion and potential data loss.

## Common Workflows

### Verify Bug Exists in Old Version

```
1. Checkout commit from before suspected bug fix
2. Run tests or reproduce bug scenario
3. Confirm bug exists (or doesn't)
4. Checkout main branch to return
5. Document findings
```

### Browse Historical Implementation

```
1. Find relevant commit in history
2. Checkout commit
3. Read through source files
4. Take notes or copy useful patterns
5. Checkout current branch
6. Apply learnings to current code
```

### Bisect to Find Bug Introduction

```
1. Checkout old commit (known working)
2. Test - works ✓
3. Checkout midpoint commit
4. Test - broken ✗
5. Narrow down range
6. Find exact commit that introduced bug
7. Checkout main
8. Fix the bug with context
```

### Salvage Code from Old Version

```
1. Checkout commit with code you need
2. Copy the relevant code/files
3. Checkout main
4. Paste and integrate salvaged code
5. Adapt to current codebase
```

## Checkout vs. Other Operations

### Checkout Commit vs. Reset

| Operation | Changes Branch Pointer | Affects History | Safe for Shared Branches |
|-----------|----------------------|-----------------|-------------------------|
| **Checkout** | No (detached HEAD) | No | Yes ✓ |
| **Reset** | Yes (moves branch) | Yes | No ✗ |

**Checkout** is view-only for branches - it doesn't change any branch pointers. **Reset** rewrites history by moving branches.

### Checkout Commit vs. Checkout Branch

| Operation | Result | Typical Use |
|-----------|--------|-------------|
| **Checkout Commit** | Detached HEAD | View history |
| **Checkout Branch** | On branch | Regular work |

**Checkout commit** is for exploring. **Checkout branch** is for doing work.

## Understanding the Warning Messages

### "HEAD is now at [commit-hash]"

This is normal when entering detached HEAD. It's informing you where HEAD points.

### "You are in 'detached HEAD' state"

Git's reminder that you're viewing a specific commit, not on a branch. The message includes instructions for creating a branch if needed.

### "Warning: you are leaving [commits] behind"

You made commits in detached HEAD and are switching away without creating a branch. Those commits will be lost unless you create a branch first.

## Best Practices

### Use for Viewing Only

Detached HEAD is perfect for read-only exploration. For making changes, create a branch first.

### Create Branch If Making Changes

If you realize you want to keep work done in detached HEAD:
1. Create a branch immediately
2. Don't rely on remembering to create it later

### Note Commit Hashes

When investigating issues, note the commit hashes you check out. This helps document your investigation process.

### Return to Branch When Done

Don't leave your repository in detached HEAD state. Always checkout a branch before closing PyGitMerge.

### Use Descriptive Branch Names

When creating branches from old commits, use names that explain why:
- `hotfix-v1.2-login-bug`
- `feature-from-stable-api`
- `investigation-crash-march-2023`

## Advanced: Detached HEAD Commits

If you accidentally made commits in detached HEAD and switched away:

### Recovery

1. **Find the commit hash:**
   ```bash
   git reflog
   ```
   Look for entries showing your detached HEAD commits

2. **Create a branch pointing to it:**
   ```
   Right-click in history (if visible) → Create Branch
   Or: Git → Create Branch → Enter commit hash
   ```

3. **Or cherry-pick specific commits:**
   ```
   Checkout target branch
   Right-click lost commit → Cherry-Pick
   ```

The commits remain in Git's object database for ~30 days even if not on any branch.

## Troubleshooting

### "Cannot checkout: uncommitted changes"

You have local changes that would be overwritten:
- **Commit** them first
- **Stash** them temporarily
- **Discard** them if not needed

### "Detached HEAD warning on every action"

This is normal - Git reminds you frequently because it's an unusual state. Create a branch or checkout a branch to stop the warnings.

### "Lost commits after leaving detached HEAD"

Commits made in detached HEAD without creating a branch are not lost immediately:
- Use `git reflog` to find them
- Create a branch pointing to the commit
- Or cherry-pick them to a branch

### "Can't push in detached HEAD"

You can't push because HEAD doesn't point to a branch:
1. Create a branch first
2. Then push the branch normally

## Keyboard Shortcuts

| Action | Shortcut |
|--------|----------|
| Checkout Commit | Right-click in History → Checkout |
| Create Branch | `Ctrl+Shift+B` |
| Return to Main | Double-click `main` in Branches panel |

## Next Steps

- Learn about [reset](reset.md) for moving branch pointers
- Understand [branches](branches.md) for creating and managing branches
- Explore [history view](history.md) for navigating commits
- Read about [cherry-pick](history.md#cherry-pick) for applying specific commits
