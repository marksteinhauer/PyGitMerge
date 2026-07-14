# Distant Dépôts

Un **distant** est un copy de votre dépôt hosted sur un server. Remotes enable backup, collaboration, et sharing votre travail avec others.

## Quick Reference

[📋 Quick Reference Card anzeigen](card:distant-operations)

## Popular Distant Hosting Services

- **GitHub** - Most popular, owned by Microsoft
- **GitLab** - Open source option, self-hostable
- **Bitbucket** - Atlassian's offering, integrates avec Jira
- **Azure DevOps** - Microsoft's enterprise solution

All travail similarly avec PyGitMerge.

## Understanding Remotes

### Origin
When vous clone un dépôt, Git automatically crée un distant called `origin` pointing à où vous cloned from.

### Distant Branches
Branches ce exist sur le distant sont shown as `origin/branch-name` dans PyGitMerge. These sont read-only references - vous can't commit directly à them.

### Tracking Branches
Un local branche can "track" un distant branche. Ce crée un relationship:
- `main` tracks `origin/main`
- `feature` tracks `origin/feature`

When tracking, Git knows où à push et pull.

## Key Operations

### Fetch
**Downloads** updates from le distant but doesn't apply them.

- Shows vous what's nouveau sur le distant
- Your working fichiers sont not changed
- Distant branches sont updated

Use: **Git → Fetch** (`Ctrl+Shift+F`)

### Pull
**Downloads AND applies** updates from le distant.

- Fetches nouveau commits
- Merges them into votre actuel branche
- Your working fichiers sont updated

Use: **Git → Pull** (`Ctrl+Shift+L`)

### Push
**Uploads** votre commits à le distant.

- Sends votre nouveau commits à le server
- Others can now voir votre travail
- Distant branche moves à votre latest commit

Use: **Git → Push** (`Ctrl+Shift+P`)

## Working avec Remotes dans PyGitMerge

### Viewing Distant Branches
In le sidebar, expand le **Remotes** section à voir:
- Distant names (usually just `origin`)
- Branches sur each distant

### Pulling Updates

1. Make sure vous're sur le branche vous want à update
2. **Git → Pull** ou `Ctrl+Shift+L`
3. If there sont conflicts, resolve them dans le Merge Editor
4. Commit le merge if needed

### Pushing Your Work

1. Make some commits sur votre local branche
2. **Git → Push** ou `Ctrl+Shift+P`
3. Enter credentials if prompted
4. Your commits sont now sur le distant

### Creating un Distant Branche

When vous push un local branche ce doesn't exist sur le distant:
1. Git crée le distant branche
2. Sets up tracking automatically
3. Others can now voir et pull votre branche

### Deleting un Distant Branche

1. Right-click le distant branche
2. Sélectionnez **Delete Distant Branche**
3. Confirm le deletion

> **Warning:** Ce deletes le branche from le server. Team members may still have local copies.

## Common Workflows

### Getting Latest Modifications

```
Fetch (see what's new) → Review → Pull (if safe)
```

Or just Pull directly if vous trust le incoming modifications.

### Sharing Your Work

```
Commit → Pull (get latest) → Resolve conflicts if any → Push
```

Always pull before pushing à avoid rejection.

### Starting Work sur un Distant Branche

1. Fetch à get le latest branche list
2. Find le branche under Remotes
3. Double-click à check it out locally

## Troubleshooting

### Push Rejected

**Cause:** Distant has commits vous don't have.

**Solution:**
1. Pull premier à get le distant commits
2. Resolve any conflicts
3. Push again

### Authentication Failed

**Cause:** Invalid credentials ou expired token.

**Solution:**
1. Check votre username/password ou token
2. GitHub users: Use personal accès token, not password
3. Check if 2FA est required

### No Tracking Branche

**Cause:** Local branche isn't connected à un distant branche.

**Solution:**
1. Push avec `--set-upstream` flag (PyGitMerge does ce automatically pour premier push)
2. Or manually set tracking dans branche paramètres

## Best Practices

### Pull Before Starting Work
Get le latest modifications before making modifications.

### Push Often
Don't accumulate too many local commits. Push regularly pour backup et visibility.

### Use Meaningful Branche Names
Distant branches sont visible à everyone. Use descriptive names.

### Don't Force Push Shared Branches
Force pushing rewrites historique et can cause problems pour others. Only do it sur votre own feature branches.

## Next Steps

- Set up [authentication](../features/authentication.md) pour votre distant
- Learn about [branches](branches.md) et distant tracking
- Explore [merging](merging.md) after pulling modifications
