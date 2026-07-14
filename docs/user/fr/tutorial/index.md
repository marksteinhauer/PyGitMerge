# Tutoriel PyGitMerge

Bienvenue dans le tutoriel PyGitMerge ! Ce guide vous accompagnera à travers toutes les opérations Git essentielles en utilisant notre interface graphique.

> **Note :** Ce tutoriel a été généré automatiquement avec de vraies captures d'écran de PyGitMerge. Si quelque chose semble différent dans votre version, l'interface a peut-être été mise à jour.

## Ce que vous apprendrez

À la fin de ce tutoriel, vous saurez comment :

- [Ouvrir un dépôt](#1-opening-a-repository)
- [Comprendre l'interface](#2-understanding-the-interface)
- [Faire votre premier commit](#3-making-your-first-commit)
- [Travailler avec les branches](#4-working-with-branches)
- [Faire des modifications dans une branche](#5-making-changes-in-a-branch)
- [Fusionner des branches](#6-merging-branches)
- [Résoudre les conflits de fusion](#7-resolving-merge-conflicts)
- [Rebasage](#8-rebasing)
- [Travailler avec les étiquettes](#9-working-with-tags)
- [Utiliser la remise](#10-using-stash)
- [Explorer l'historique](#11-exploring-history)
- [Résumé](#12-summary)

## Prérequis

- PyGitMerge installé et en cours d'exécution
- Compréhension de base de ce qu'est Git (voir [What is Git?](../concepts/what-is-git.md))

---

## 1. Ouvrir un dépôt

La première étape est d'ouvrir un dépôt Git dans PyGitMerge. Vous pouvez ouvrir un dépôt existant ou en cloner un depuis une URL distante.

### Étape 1 : Démarrer PyGitMerge

Lorsque vous ouvrez PyGitMerge pour la première fois, vous verrez une fenêtre vide. Pour ouvrir un dépôt, allez dans **Fichier → Ouvrir un dépôt** ou appuyez sur **Ctrl+O**.

![Start PyGitMerge](images/01_empty_window.png)

### Étape 2 : Dépôt ouvert

Après avoir sélectionné le dossier de votre dépôt, PyGitMerge charge le dépôt. Le titre de la fenêtre affiche le nom du dépôt, et vous pouvez voir vos branches dans le panneau de gauche.

![Repository Opened](images/02_repository_opened.png)

> **Conseils :**
> - Les dépôts récents apparaissent dans Fichier → Dépôts récents
> - Vous pouvez également glisser-déposer un dossier sur la fenêtre


## 2. Comprendre l'interface

Explorons l'interface de PyGitMerge. Comprendre ces zones vous aidera à travailler efficacement avec Git.

### Étape 1 : Zones de la fenêtre principale

La fenêtre PyGitMerge est divisée en plusieurs zones :

1. **Barre de menu** - Accéder à toutes les fonctionnalités et paramètres
2. **Toolbar** - Quick access to common actions (Fetch, Pull, Push, etc.)
3. **Branche Panel** - View and manage branches and tags
4. **Main Content Area** - Shows Modifications, Fichiers, or Historique depending on sélectionnezed tab
5. **Status Bar** - Shows branche actuellee and repository status

![Main Window Areas](images/03_ui_overview.png)

### Étape 2 : Modifications Tab

The **Modifications** tab affiche modified fichiers in your working directory. This is where you indexer fichiers and créer commits. Currently it's empty because we haven't made any modifications yet.

![Onglet Modifications](images/04_changes_tab.png)

### Étape 3 : Historique Tab

The **Historique** tab affiche all commits in le dépôt. You can voir le commit message, auteur, and date for each commit. Cliquez on a commit to voir its details and changed fichiers.

![Onglet Historique](images/05_history_tab.png)

> **Conseils :**
> - Double-cliquez a fichier in le commit details to voir the diff
> - Right-cliquez a commit for options like Cherry-pick or Revert


## 3. Faire votre premier commit

A commit is a snapshot of your project at a specific point in time. Voyons créer a new fichier and commit it to le dépôt.

### Étape 1 : New Fichier Detected

Après creating `hello.py`, PyGitMerge detects it as a new untracked fichier. The fichier apparaît in the **Désindexerd Modifications** section with a green 'A' (for Added) indicator.

![New File Detected](images/06_new_file_unstaged.png)

### Étape 2 : Indexer the Fichier

Cliquez the **+** bouton suivant to the fichier (or sélectionnez it and appuyez sur **Ctrl+A**) to indexer it. Indexerd fichiers move to the **Indexerd Modifications** section and will be included in the suivant commit.

![Indexer the File](images/07_file_staged.png)

> **Conseils :**
> - You can indexer all fichiers at once with the 'Tout indexer' bouton
> - Double-cliquez a fichier to voir what changed

### Étape 3 : Commit Créerd

Après entrezing a commit message and cliquezing **Commit**, your modifications are saved. The Historique tab affiche maintenant your new commit at the top.

![Commit Créerd](images/08_commit_created.png)

> **Conseils :**
> - Write meaningful commit messages that describe WHY you made la modification
> - The d'abord line should be a short summary (50 chars or less)


## 4. Travailler avec les branches

Branchees let you work on different features or fixes in isolation. The main branche (usually called 'main') contains your stable code.

### Étape 1 : Branche Panel

The Branche Panel on the left affiche all local and distant branches. The branche actuellee is highlighted. Right-cliquez to voir available actions.

![Panneau des branches](images/09_branch_panel.png)

### Étape 2 : Créer a Nouvelle branchee

Right-cliquez in the Branche Panel and sélectionnez **Créer Branche**. Entrez a descriptive name like `feature/add-goodbye`. The nouvelle branchee is créerd and checked out automatically.

![Créer a Nouvelle branche](images/10_new_branch_created.png)

> **Conseils :**
> - Use prefixes like feature/, bugfix/, hotfix/ to organize branches
> - Branche names cannot contain spaces - use hyphens instead


## 5. Faire des modifications dans une branchee

Maintenant, make some modifications in our feature branche, ensuite switch back to main and make different modifications there.

### Étape 1 : Commit in Feature Branche

We've added `goodbye.py` and committed it to our feature branche. This commit only exists in the `feature/add-goodbye` branche.

![Commit in Feature Branch](images/11_feature_branch_commit.png)

### Étape 2 : Switch Back to Main

Double-cliquez **main** in the Branche Panel to switch branches. Remarquez que `goodbye.py` disapparaît - it only exists in the feature branche!

![Switch Back to Main](images/12_switched_to_main.png)

> **Conseils :**
> - Always commit or stash your modifications avant switching branches
> - PyGitMerge will warn you if you have uncommitted modifications

### Étape 3 : Different Modifications in Main

We've updated `main.py` in the main branche. Now the two branches have diverged - each has modifications the other doesn't have.

![Different Changes in Main](images/13_main_branch_commit.png)


## 6. Fusionner des branches

Quand your feature is complete, you merge it into the main branche. This combines the modifications from both branches.

### Étape 1 : Start the Merge

Make sure you're on the **main** branche (la branchee you want to merge INTO). Right-cliquez **feature/add-goodbye** and sélectionnez **Merge into main**.

![Start the Merge](images/14_before_merge.png)

### Étape 2 : Merge Complete

The merge was successful! The Historique affiche maintenant the merge commit, which combines both branches. Remarquez how the graph affiche la brancheees joining together.

![Merge Complete](images/15_after_merge.png)

> **Conseils :**
> - The merge commit has two parent commits - one from each branche
> - You can delete the feature branche après merging


## 7. Résoudre les conflits de fusion

Sometimes Git can't automatically merge modifications because both branches modified the same lines. This is called a merge conflict.

### Étape 1 : Conflicting Modifications

We've créerd a situation where both branches modified the `greet()` function in `utils.py` differently. Quand we try to merge, Git won't know which version to keep.

![Conflicting Changes](images/16_before_conflict_merge.png)

### Étape 2 : Conflict Detected

PyGitMerge affiche the conflicted fichier in the Modifications tab with a special conflict indicator. The fichier contains conflict markers that afficher both versions of the conflicting code.

![Conflict Detected](images/17_merge_conflict_detected.png)

### Étape 3 : Resolve the Conflict

To resolve the conflict:

1. Double-cliquez the conflicted fichier to open the **Merge Editor**
2. The editor affiche three panneaus: **Ours** (main), **Base** (common ancestor), and **Theirs** (feature)
3. Choose which modifications to keep using the **Accept** boutons
4. Or edit the result manually in the bottom panneau
5. Cliquez **Save** quand done

![Resolve the Conflict](images/18_conflict_in_changes.png)

> **Conseils :**
> - Use keyboard shortcuts: Alt+1 (Ours), Alt+2 (Theirs), Alt+3 (Both)
> - Alt+Up/Down navigates between conflicts

### Étape 4 : Conflict Resolved

Après resolving all conflicts and committing, the merge is complete. The Historique affiche the merge commit, and both branches' modifications are now combined in main.

![Conflict Resolved](images/19_conflict_resolved.png)


## 8. Rebasage

Rebase is an alternative to merge that créers a linear historique. It 'replays' your commits on top of another branche.

### Étape 1 : Avant Rebase

We have a feature branche with two commits. We want to rebase it onto main to créer a cleaner, linear historique.

![Avant Rebase](images/20_before_rebase.png)

### Étape 2 : Start Rebase

Right-cliquez the target branche (main) and sélectionnez **Rebase Current onto This**. Cela va replay your feature branche commits on top of main.

![Start Rebase](images/21_rebase_menu.png)

> **Conseils :**
> - Never rebase commits that have been pushed to a shared distant
> - Rebase créers new commit hashes - les commits are recréerd

### Étape 3 : Rebase Complete

Après rebasing, les commits apparaître as if they were made directly on main. This créers a cleaner, linear historique without merge commits.

![Rebase Complete](images/22_after_rebase.png)


## 9. Travailler avec les étiquettes

Tags mark specific points in historique, typically used for release versions like v1.0.0 or v2.1.0.

### Étape 1 : Tags in Branche Panel

Tags apparaître in the Branche Panel below la brancheees. Right-cliquez to créer a new tag or manage existing ones.

![Tags in Panneau des branches](images/23_tags_section.png)

### Étape 2 : Créer a Tag

Right-cliquez in the Tags section and sélectionnez **Créer Tag**. Entrez a name (like `v1.0.0`) and optionally a message. The tag now apparaît in the list.

![Créer a Tag](images/24_tag_created.png)

> **Conseils :**
> - Use semantic versioning: MAJOR.MINOR.PATCH
> - Annotated tags (with messages) are recommended for releases


## 10. Utiliser la remise

Stash lets you temporarily save uncommitted modifications, switch branches to do something else, ensuite come back and restore your work.

### Étape 1 : Uncommitted Modifications

You're working on something but need to switch branches urgently. You don't want to commit unfinished work, but you also don't want to lose it.

![Uncommitted Changes](images/25_uncommitted_changes.png)

### Étape 2 : Stash Your Modifications

Go to **Git → Stash** (ou appuyez sur **Ctrl+Shift+S**). Entrez an optional message describing what you were working on, ensuite cliquez **Stash**.

![Stash Your Changes](images/26_stash_menu.png)

### Étape 3 : Modifications Stashed

Your working directory is now clean - the modifications are safely stored in the stash. You can now switch branches freely.

![Changes Stashed](images/27_after_stash.png)

> **Conseils :**
> - You can have multiple stashes
> - Use 'Stash → Apply' to restore modifications while keeping the stash
> - Use 'Stash → Pop' to restore and remove the stash


## 11. Explorer l'historique

The Historique view lets you browse all commits, compare modifications, and understand how your project evolved.

### Étape 1 : Browse Commits

The Historique tab affiche all commits with their message, auteur, and date. Cliquez on a commit to voir details and the fichiers that were changed.

![Browse Commits](images/28_history_overview.png)

### Étape 2 : View Commit Details

Quand you sélectionnez a commit, the details panneau affiche the full commit message, auteur information, and a list of all changed fichiers.

![View Commit Details](images/29_commit_details.png)

> **Conseils :**
> - Double-cliquez a fichier to voir the diff
> - Right-cliquez a commit for actions like Cherry-pick or Revert

### Étape 3 : Compare Commits

To compare two commits, **Ctrl+Cliquez** to sélectionnez both, ensuite clic droit and choose **Compare**. This affiche all differences between those two points.

![Compare Commits](images/30_compare_commits.png)


## 12. Résumé

Congratulations! You've learned the essential Git operations with PyGitMerge.

### Étape 1 : What You've Learned

In this tutorial, you've learned how to:

- **Open repositories** and navigate the interface
- **Make commits** by staging and committing modifications
- **Work with branches** - créer, switch, and delete
- **Merge branches** and resolve conflicts
- **Use rebase** for cleaner historique
- **Créer tags** for releases
- **Use stash** to save work temporarily
- **Explore historique** and compare commits

Keep practicing these skills, and Git will become deuxièmement nature!

![What You've Learned](images/31_final_state.png)


---

## Suivant Steps

Congratulations! You've completed the PyGitMerge tutorial. Here are some resources to continue learning:

- [Keyboard Shortcuts](../keyboard-shortcuts.md) - Speed up your workflow
- [Branch Management](../features/branches.md) - Advanced brancheing
- [Merge Editor](../features/merge-editor.md) - Conflict resolution details

*Happy coding with PyGitMerge!*
