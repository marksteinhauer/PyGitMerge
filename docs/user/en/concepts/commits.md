# Commits

A **commit** is a snapshot of your project at a specific point in time. It's like a save point - you can always return to it later.

## What Makes Up a Commit?

### The Changes
The actual modifications to files - lines added, removed, or changed.

### A Message
A description explaining what was changed and why. Good messages make history useful.

### Metadata
- **Author**: Who made the commit
- **Date/Time**: When it was made
- **Unique ID**: A hash like `a1b2c3d` that identifies this commit

### Parent Commit
Each commit (except the first) points to its parent, forming a chain of history.

## Making a Commit in PyGitMerge

### Step 1: Make Changes
Edit files in your project using any editor.

### Step 2: Review Changes
In the Changes tab, you'll see:
- **Unstaged Changes**: Modified files not yet marked for commit
- **Staged Changes**: Files ready to be committed

Click on a file to see exactly what changed (the "diff").

### Step 3: Stage Files
Check the box next to each file you want to include. You don't have to commit everything at once - you can stage just the files related to one logical change.

### Step 4: Write a Commit Message
In the text box, describe your changes:

**Good messages:**
- "Fix login button not responding on mobile"
- "Add user profile page with avatar support"
- "Update dependencies to fix security vulnerability"

**Poor messages:**
- "Fixed stuff"
- "WIP"
- "asdfasdf"

### Step 5: Commit
Click the **Commit** button. Your changes are now saved in Git history.

## Viewing Commit History

The **History tab** shows all commits in your repository:
- Most recent commits at the top
- Click a commit to see its details
- See which files changed and the exact modifications

## Working with Commits

### Viewing a Past Commit
Click on any commit in the History tab to see:
- The commit message
- Files that were changed
- The actual changes (diff)

### Undoing the Last Commit
If you committed by mistake:
1. Right-click the commit in History → **Revert**
2. Your changes return to the staging area
3. Modify and recommit, or unstage entirely

### Cherry-Picking
To apply a specific commit to your current branch:
1. Find the commit in History
2. Right-click → **Cherry-pick**
3. The changes from that commit are applied

## Best Practices

### Commit Often
Small, frequent commits are better than large, rare ones. They're easier to understand and safer to undo.

### One Logical Change Per Commit
Each commit should represent one complete thought:
- "Add login feature" (good - one feature)
- "Add login, fix typos, update readme" (not ideal - three unrelated changes)

### Write Meaningful Messages
Your future self will thank you. Include:
- **What** changed (briefly)
- **Why** it changed (if not obvious)

### Review Before Committing
Always check the staged changes before committing. Make sure you're not including unintended files.

## Next Steps

- Learn about [branches](branches.md) for parallel development
- Understand how to [push](remotes.md) commits to a remote repository
- Explore [merging](merging.md) to combine branches
