# Branches

A **branch** is an independent line of development. Branches let you work on different features or fixes without affecting the main codebase.

## Why Use Branches?

### Isolation
Work on a new feature without breaking working code. If something goes wrong, your main branch is unaffected.

### Parallel Development
Multiple people can work on different features simultaneously, each on their own branch.

### Experimentation
Try out ideas on a branch. If they don't work, delete the branch. If they do, merge them in.

## Understanding Branches

### The Main Branch
Every repository has a main branch (often called `main` or `master`). This typically contains stable, working code.

### Feature Branches
Created from main to work on something specific:
- `feature/user-login`
- `bugfix/button-alignment`
- `experiment/new-algorithm`

### The Branch Pointer
A branch is just a pointer to a commit. When you make a new commit on a branch, the pointer moves forward.

## Working with Branches in PyGitMerge

### Viewing Branches
The left sidebar shows all branches:
- **Local branches**: On your computer
- **Remote branches**: On the server (like GitHub)

The current branch is highlighted.

### Creating a New Branch

1. Click the **+ New Branch** button in the sidebar, or
2. Right-click the branch you want to branch from
3. Select **Create Branch**
4. Enter a descriptive name
5. Click Create

You'll automatically switch to the new branch.

### Switching Branches

1. Double-click the branch in the sidebar, or
2. Right-click → **Checkout**

Your files will update to match the selected branch.

> **Note:** You may need to commit or stash changes before switching. PyGitMerge will warn you if there are uncommitted changes.

### Renaming a Branch

1. Right-click the branch
2. Select **Rename**
3. Enter the new name
4. Press Enter

### Deleting a Branch

1. Right-click the branch
2. Select **Delete**
3. Confirm the deletion

> **Warning:** You can't delete the branch you're currently on. Switch to a different branch first.

## Common Workflows

### Feature Branch Workflow

1. Create a branch from `main` for your feature
2. Make commits on your feature branch
3. When complete, merge the feature back into `main`
4. Delete the feature branch

### Bugfix Workflow

1. Create a branch from `main` named `bugfix/description`
2. Fix the bug and commit
3. Merge back to `main`
4. Delete the bugfix branch

## Branch Best Practices

### Keep Branch Names Descriptive
Use prefixes like `feature/`, `bugfix/`, `experiment/` to categorize branches.

### Keep Branches Short-Lived
Long-running branches diverge from main and become harder to merge. Finish and merge quickly.

### Delete Merged Branches
Once merged, delete the branch to keep things tidy. The commits are preserved in the main branch.

### Pull Main into Your Branch Regularly
If you're working on a feature for a while, periodically merge `main` into your branch to stay up-to-date and catch conflicts early.

## Handling Uncommitted Changes

When switching branches, Git needs your working directory to be clean. You have options:

1. **Commit** your changes (if they're ready)
2. **Stash** your changes (save them temporarily)
3. **Discard** your changes (lose them - be careful!)

PyGitMerge will prompt you to choose.

## Next Steps

- Learn about [merging](merging.md) branches together
- Handle [conflicts](conflicts.md) when merging
- Use [stash](../features/stash.md) to save work temporarily
