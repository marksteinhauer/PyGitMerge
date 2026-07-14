# Remote Repositories

A **remote** is a copy of your repository hosted on a server. Remotes enable backup, collaboration, and sharing your work with others.

## Quick Reference

[📋 Quick Reference Card anzeigen](card:remote-operations)

## Popular Remote Hosting Services

- **GitHub** - Most popular, owned by Microsoft
- **GitLab** - Open source option, self-hostable
- **Bitbucket** - Atlassian's offering, integrates with Jira
- **Azure DevOps** - Microsoft's enterprise solution

All work similarly with PyGitMerge.

## Understanding Remotes

### Origin
When you clone a repository, Git automatically creates a remote called `origin` pointing to where you cloned from.

### Remote Branches
Branches that exist on the remote are shown as `origin/branch-name` in PyGitMerge. These are read-only references - you can't commit directly to them.

### Tracking Branches
A local branch can "track" a remote branch. This creates a relationship:
- `main` tracks `origin/main`
- `feature` tracks `origin/feature`

When tracking, Git knows where to push and pull.

## Key Operations

### Fetch
**Downloads** updates from the remote but doesn't apply them.

- Shows you what's new on the remote
- Your working files are not changed
- Remote branches are updated

Use: **Git → Fetch** (`Ctrl+Shift+F`)

### Pull
**Downloads AND applies** updates from the remote.

- Fetches new commits
- Merges them into your current branch
- Your working files are updated

Use: **Git → Pull** (`Ctrl+Shift+L`)

### Push
**Uploads** your commits to the remote.

- Sends your new commits to the server
- Others can now see your work
- Remote branch moves to your latest commit

Use: **Git → Push** (`Ctrl+Shift+P`)

## Working with Remotes in PyGitMerge

### Viewing Remote Branches
In the sidebar, expand the **Remotes** section to see:
- Remote names (usually just `origin`)
- Branches on each remote

### Pulling Updates

1. Make sure you're on the branch you want to update
2. **Git → Pull** or `Ctrl+Shift+L`
3. If there are conflicts, resolve them in the Merge Editor
4. Commit the merge if needed

### Pushing Your Work

1. Make some commits on your local branch
2. **Git → Push** or `Ctrl+Shift+P`
3. Enter credentials if prompted
4. Your commits are now on the remote

### Creating a Remote Branch

When you push a local branch that doesn't exist on the remote:
1. Git creates the remote branch
2. Sets up tracking automatically
3. Others can now see and pull your branch

### Deleting a Remote Branch

1. Right-click the remote branch
2. Select **Delete Remote Branch**
3. Confirm the deletion

> **Warning:** This deletes the branch from the server. Team members may still have local copies.

## Common Workflows

### Getting Latest Changes

```
Fetch (see what's new) → Review → Pull (if safe)
```

Or just Pull directly if you trust the incoming changes.

### Sharing Your Work

```
Commit → Pull (get latest) → Resolve conflicts if any → Push
```

Always pull before pushing to avoid rejection.

### Starting Work on a Remote Branch

1. Fetch to get the latest branch list
2. Find the branch under Remotes
3. Double-click to check it out locally

## Troubleshooting

### Push Rejected

**Cause:** Remote has commits you don't have.

**Solution:**
1. Pull first to get the remote commits
2. Resolve any conflicts
3. Push again

### Authentication Failed

**Cause:** Invalid credentials or expired token.

**Solution:**
1. Check your username/password or token
2. GitHub users: Use personal access token, not password
3. Check if 2FA is required

### No Tracking Branch

**Cause:** Local branch isn't connected to a remote branch.

**Solution:**
1. Push with `--set-upstream` flag (PyGitMerge does this automatically for first push)
2. Or manually set tracking in branch settings

## Best Practices

### Pull Before Starting Work
Get the latest changes before making modifications.

### Push Often
Don't accumulate too many local commits. Push regularly for backup and visibility.

### Use Meaningful Branch Names
Remote branches are visible to everyone. Use descriptive names.

### Don't Force Push Shared Branches
Force pushing rewrites history and can cause problems for others. Only do it on your own feature branches.

## Next Steps

- Set up [authentication](../features/authentication.md) for your remote
- Learn about [branches](branches.md) and remote tracking
- Explore [merging](merging.md) after pulling changes
