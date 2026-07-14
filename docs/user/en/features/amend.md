# Amend Last Commit

**Amend** lets you modify the most recent commit instead of creating a new one. Perfect for fixing typos, adding forgotten files, or improving commit messages.

## Quick Reference

Amend replaces the last commit entirely - it changes the commit SHA. Only amend commits that haven't been pushed yet.

## When to Use Amend

### Fix Commit Message
You made a typo in the commit message or want to improve the description.

### Add Forgotten Files
You committed but forgot to include a file that should have been part of the same logical change.

### Update Changes
You committed too early and want to add more modifications to the same commit.

### Combine Small Fixes
You made a quick fix right after committing and want to combine them into one commit.

> **Important:** Only amend commits that exist only on your local machine. Amending pushed commits requires force-pushing, which can cause problems for collaborators.

## How Amend Works

### Normal Commit Flow
```
Before:  C1 - C2 - C3 (HEAD)

After:   C1 - C2 - C3 - C4 (new commit)
```

### Amend Flow
```
Before:  C1 - C2 - C3 (HEAD)
         Changes staged

After:   C1 - C2 - C3' (same position, different SHA)
         Changes incorporated into C3
```

**What Changes:**
- Commit SHA (commits are immutable, so Git creates a new one)
- Commit content (files added/modified)
- Commit message (if you change it)
- Author timestamp (updated to current time)

**What Stays:**
- Commit history position (still the last commit)
- Original author name
- Parent commit(s)

## Amending a Commit

### From Changes View

1. Make your changes (fix files, stage forgotten files, etc.)
2. Stage the changes you want to add
3. Click **Amend Last Commit** button
4. Confirm the operation
5. The commit message editor opens with the previous message
6. Edit the message if needed, or keep it the same
7. Click **Commit**

The last commit is replaced with a new one containing the combined changes.

### Amend Confirmation

Before amending, you'll see a confirmation dialog:

```
┌─────────────────────────────────────────────┐
│ Amend Last Commit?                       [?]│
├─────────────────────────────────────────────┤
│ Current commit:                             │
│   abc1234: Add user authentication          │
│   Author: John Doe                          │
│   Date: 2026-01-30 14:30                    │
│                                             │
│ This will:                                  │
│  • Replace the last commit                  │
│  • Change the commit SHA                    │
│  • Add currently staged changes             │
│  • Open message editor                      │
│                                             │
│ ⚠️ Warning: Only amend commits that haven't │
│   been pushed to a shared branch!          │
│                                             │
├─────────────────────────────────────────────┤
│                    [Cancel]  [Amend Commit] │
└─────────────────────────────────────────────┘
```

## Common Workflows

### Fix Typo in Commit Message

```
1. Look at last commit - notice typo: "Add authentification"
2. Click "Amend Last Commit" (no file changes needed)
3. Confirm amend
4. Edit message: "Add authentication" ✓
5. Click Commit
6. Message is fixed, same files included
```

### Add Forgotten File

```
1. Just committed "Add login feature"
2. Realize you forgot login_helper.py
3. Make changes to login_helper.py (if needed)
4. Stage login_helper.py
5. Click "Amend Last Commit"
6. Confirm amend
7. Keep or edit commit message
8. Click Commit
9. Both login.py and login_helper.py are now in the same commit
```

### Improve Changes Before Push

```
1. Committed "Implement user settings"
2. Test it - find a small bug
3. Fix the bug
4. Stage the fix
5. Click "Amend Last Commit"
6. Confirm amend
7. Message: "Implement user settings (with bug fix)"
8. Click Commit
9. Clean, complete commit ready to push
```

### Combine Multiple Quick Fixes

```
1. Commit: "Update README"
2. Notice another typo in README
3. Fix it and stage
4. Amend commit
5. Notice formatting issue
6. Fix it and stage
7. Amend again
8. Final commit includes all README improvements
```

## What Gets Amended

### Files

**Currently staged changes** are added to (or replace) the last commit:
- New files you've staged
- Modifications to existing files
- File deletions

**Unstaged changes** are NOT included (just like normal commits).

### Commit Message

You can:
- **Keep** the original message (click Commit without editing)
- **Edit** the message (modify text before clicking Commit)
- **Completely replace** the message (clear and write new text)

### Metadata

- **SHA changes** - Always (commits are immutable)
- **Author name** - Stays the same
- **Author date** - Updates to current time
- **Committer** - Updates to you and current time

## Safety and Warnings

### Unpushed Commits Only

**Safe:** Amending local commits that exist only on your machine
```
Local:   C1 - C2 - C3 (amend this ✓)
Remote:  C1 - C2
```

**Dangerous:** Amending commits that have been pushed
```
Local:   C1 - C2 - C3 (amending this ✗)
Remote:  C1 - C2 - C3 (already pushed!)
```

If you amend a pushed commit:
- The SHA changes locally but not on the remote
- You'll need to force-push to update the remote
- Collaborators will have conflicts
- Their work may be disrupted

### Pushed Commit Warning

PyGitMerge warns you if you're about to amend a commit that has been pushed:

```
⚠️ Warning: Amending Pushed Commit!

The commit you're amending exists on the remote.
Amending will require force-push and may cause
problems for collaborators.

Are you sure you want to continue?

[Cancel]  [Amend Anyway]
```

**Best Practice:** If you need to fix a pushed commit, use `revert` instead, or coordinate with your team before force-pushing.

### No Commits to Amend

If there are no commits yet (empty repository), the Amend button is disabled.

You need at least one commit before you can amend.

## Amend vs. Other Operations

### Amend vs. New Commit

| Aspect | Amend | New Commit |
|--------|-------|------------|
| History | Replaces last commit | Adds new commit |
| Commit count | Stays same | Increases by 1 |
| SHA of last commit | Changes | New SHA added |
| Safe for pushed commits | No | Yes |
| Use when | Small fix to last commit | Separate logical change |

**Rule of thumb:** If the change logically belongs with the last commit, amend. If it's a separate change, make a new commit.

### Amend vs. Reset + Commit

| Aspect | Amend | Reset Soft + Commit |
|--------|-------|---------------------|
| Steps | One operation | Two operations |
| Convenience | Easy, built-in | More manual |
| Result | Same | Same |
| Message | Auto-filled with previous | Start from scratch (unless copied) |

**Amend is simpler** for the common case of fixing the last commit. Reset is more flexible for complex scenarios (like combining multiple commits).

### Amend vs. Interactive Rebase

| Aspect | Amend | Interactive Rebase |
|--------|-------|-------------------|
| Commits affected | Last commit only | Any commit(s) |
| Complexity | Simple | Advanced |
| Learning curve | Easy | Steeper |
| Use when | Quick last-commit fix | Rewriting multiple commits |

**Use amend** for simple last-commit fixes. **Use interactive rebase** when you need to modify older commits or reorganize history.

## Best Practices

### Amend Before Push

Make amending a habit:
1. Make commit
2. Test/review the changes
3. Fix any issues
4. Amend before pushing

This keeps your public history clean.

### Amend Multiple Times

Don't hesitate to amend multiple times while perfecting a commit:
```
Commit → Test → Fix → Amend → Test → Fix → Amend → Push ✓
```

Each amend replaces the previous attempt until you're satisfied.

### Descriptive Commit Messages

When amending to add forgotten files, update the message to reflect the complete change:
- Before: "Add user model"
- After: "Add user model and validation tests"

### Review What You're Amending

Before clicking Amend:
- Check what's currently staged (these changes will be added)
- Review the last commit message (you can keep or change it)
- Verify the last commit hasn't been pushed

### Don't Amend Merge Commits

While technically possible, amending merge commits can be confusing and error-prone. If you need to fix a merge, consider:
- Reverting the merge and re-merging
- Making a new commit with the fix
- Using reset to undo and redo the merge

## Troubleshooting

### "Amend Last Commit" Button is Disabled

**Reasons:**
- No commits exist yet (empty repository)
- Repository is in a special state (rebasing, merging, etc.)

**Solution:**
- Make your first commit normally
- Complete or abort the ongoing operation

### "Cannot amend: unpushed changes"

This isn't actually an error with amend - you probably have unstaged changes you meant to include:

**Solution:**
- Stage the changes you want in the amended commit
- Or stash/discard changes you don't want

### After Amend, Push is Rejected

If you amended a commit that was already pushed:

```
error: failed to push some refs
hint: Updates were rejected because the tip of your current branch is behind
```

**Solution Options:**

1. **Recommended:** Undo the amend and make a new commit instead
   ```
   Reset (soft) to previous commit
   Create new commit with changes
   Push normally
   ```

2. **If coordinated with team:** Force push
   ```
   git push --force
   ⚠️ Warning: Only do this if you know what you're doing!
   ```

### Accidentally Amended Wrong Commit

If you amended but meant to create a new commit:

**Recovery:**
```
1. Git → Reset Soft to previous commit
2. Creates new commit with the changes
3. Original commit is restored
4. Changes are still staged
```

Or use reflog to find the pre-amend commit SHA and reset to it.

### Amend Changed More Than Expected

Amend replaces the entire commit, not just parts of it:
- All previously staged changes go into the amended commit
- Partial amending isn't possible directly

**Solution:**
- Use Reset (soft) to undo the amend
- Stage only the changes you want
- Amend again (or create new commit)

## Keyboard Shortcuts

While there's no default keyboard shortcut for amend, the workflow is:

1. `Ctrl+K` - Focus commit message area (if configured)
2. Click "Amend Last Commit"
3. Edit message
4. `Ctrl+Enter` - Commit (if configured)

Check [Settings](settings.md) to configure commit shortcuts.

## Technical Details

### How Git Implements Amend

Behind the scenes, `git commit --amend`:
1. Takes the parent of the current HEAD commit
2. Creates a new commit with that parent
3. Includes staged changes plus changes from the current HEAD
4. Moves the branch pointer to the new commit
5. The old commit becomes unreachable (garbage collected later)

The old commit isn't deleted immediately - it exists in Git's object database for ~30 days and can be recovered via reflog.

### Amend and Branches

Amending only affects the current branch:
```
main:    C1 - C2 - C3 (amend to C3')
feature: C1 - C2 - C4

After amend:
main:    C1 - C2 - C3'
feature: C1 - C2 - C4 (unchanged)
```

Other branches pointing to the old commit are unaffected.

## Next Steps

- Learn about [reset](reset.md) for modifying multiple commits
- Understand [stashing](stash.md) for saving work before amending
- Explore [commit best practices](../best-practices/commit-messages.md)
- Read about [interactive rebase](../concepts/rebasing.md) for advanced history editing
