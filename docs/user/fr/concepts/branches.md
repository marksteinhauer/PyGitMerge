# Branches

Un **branche** est un independent line de development. Branches let vous travail sur different features ou fixes without affecting le main codebase.

## Why Use Branches?

### Isolation
Work sur un nouveau feature without breaking working code. If something goes wrong, votre main branche est unaffected.

### Parallel Development
Multiple people can travail sur different features simultaneously, each sur their own branche.

### Experimentation
Try out ideas sur un branche. If they don't travail, delete le branche. If they do, merge them dans.

## Understanding Branches

### Le Main Branche
Every dépôt has un main branche (often called `main` ou `master`). Ce typically contient stable, working code.

### Feature Branches
Created from main à travail sur something specific:
- `feature/user-login`
- `bugfix/button-alignment`
- `experiment/new-algorithm`

### Le Branche Pointer
Un branche est just un pointer à un commit. When vous make un nouveau commit sur un branche, le pointer moves forward.

## Working avec Branches dans PyGitMerge

### Viewing Branches
Le left sidebar affiche all branches:
- **Local branches**: On votre computer
- **Distant branches**: On le server (like GitHub)

Le actuel branche est highlighted.

### Creating un Nouveau Branche

1. Cliquez le **+ Nouveau Branche** button dans le sidebar, ou
2. Right-click le branche vous want à branche from
3. Sélectionnez **Create Branche**
4. Enter un descriptive name
5. Cliquez Create

You'll automatically basculer à le nouveau branche.

### Switching Branches

1. Double-click le branche dans le sidebar, ou
2. Right-click → **Checkout**

Your fichiers va update à match le selected branche.

> **Note:** You may need à commit ou remise modifications before switching. PyGitMerge va warn vous if there sont uncommitted modifications.

### Renaming un Branche

1. Right-click le branche
2. Sélectionnez **Rename**
3. Enter le nouveau name
4. Press Enter

### Deleting un Branche

1. Right-click le branche
2. Sélectionnez **Delete**
3. Confirm le deletion

> **Warning:** You can't delete le branche vous're currently sur. Switch à un different branche premier.

## Common Workflows

### Feature Branche Workflow

1. Create un branche from `main` pour votre feature
2. Make commits sur votre feature branche
3. When complete, merge le feature back into `main`
4. Delete le feature branche

### Bugfix Workflow

1. Create un branche from `main` named `bugfix/description`
2. Fix le bug et commit
3. Merge back à `main`
4. Delete le bugfix branche

## Branche Best Practices

### Keep Branche Names Descriptive
Use prefixes like `feature/`, `bugfix/`, `experiment/` à categorize branches.

### Keep Branches Short-Lived
Long-running branches diverge from main et become harder à merge. Finish et merge quickly.

### Delete Merged Branches
Once merged, delete le branche à keep things tidy. Le commits sont preserved dans le main branche.

### Pull Main into Your Branche Regularly
If vous're working sur un feature pour un while, periodically merge `main` into votre branche à stay up-à-date et catch conflicts early.

## Handling Uncommitted Modifications

When switching branches, Git needs votre working directory à be clean. You have options:

1. **Commit** votre modifications (if they're ready)
2. **Remise** votre modifications (save them temporarily)
3. **Discard** votre modifications (lose them - be careful!)

PyGitMerge va prompt vous à choose.

## Next Steps

- Learn about [merging](merging.md) branches together
- Handle [conflicts](conflicts.md) when merging
- Use [remise](../features/stash.md) à save travail temporarily
