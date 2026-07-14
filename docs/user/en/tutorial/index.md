# PyGitMerge Tutorial

Welcome to the PyGitMerge tutorial! This guide will walk you through all the essential Git operations using our graphical interface.

> **Note:** This tutorial was automatically generated with real screenshots from PyGitMerge. If something looks different in your version, the interface may have been updated.

## What You'll Learn

By the end of this tutorial, you'll know how to:

- [Opening a Repository](#1-opening-a-repository)
- [Understanding the Interface](#2-understanding-the-interface)
- [Making Your First Commit](#3-making-your-first-commit)
- [Working with Branches](#4-working-with-branches)
- [Making Changes in a Branch](#5-making-changes-in-a-branch)
- [Merging Branches](#6-merging-branches)
- [Resolving Merge Conflicts](#7-resolving-merge-conflicts)
- [Rebasing](#8-rebasing)
- [Working with Tags](#9-working-with-tags)
- [Using Stash](#10-using-stash)
- [Exploring History](#11-exploring-history)
- [Summary](#12-summary)

## Prerequisites

- PyGitMerge installed and running
- Basic understanding of what Git is (see [What is Git?](../concepts/what-is-git.md))

---

## 1. Opening a Repository

The first step is to open a Git repository in PyGitMerge. You can open an existing repository or clone one from a remote URL.

### Step 1: Start PyGitMerge

When you first open PyGitMerge, you'll see an empty window. To open a repository, go to **File → Open Repository** or press **Ctrl+O**.

![Start PyGitMerge](images/01_empty_window.png)

### Step 2: Repository Opened

After selecting your repository folder, PyGitMerge loads the repository. The window title shows the repository name, and you can see your branches in the left panel.

![Repository Opened](images/02_repository_opened.png)

> **Tips:**
> - Recent repositories appear in File → Recent Repositories
> - You can also drag & drop a folder onto the window


## 2. Understanding the Interface

Let's explore the PyGitMerge interface. Understanding these areas will help you work efficiently with Git.

### Step 1: Main Window Areas

The PyGitMerge window is divided into several areas:

1. **Menu Bar** - Access all features and settings
2. **Toolbar** - Quick access to common actions (Fetch, Pull, Push, etc.)
3. **Branch Panel** - View and manage branches and tags
4. **Main Content Area** - Shows Changes, Files, or History depending on selected tab
5. **Status Bar** - Shows current branch and repository status

![Main Window Areas](images/03_ui_overview.png)

### Step 2: Changes Tab

The **Changes** tab shows modified files in your working directory. This is where you stage files and create commits. Currently it's empty because we haven't made any changes yet.

![Changes Tab](images/04_changes_tab.png)

### Step 3: History Tab

The **History** tab shows all commits in the repository. You can see the commit message, author, and date for each commit. Click on a commit to see its details and changed files.

![History Tab](images/05_history_tab.png)

> **Tips:**
> - Double-click a file in the commit details to see the diff
> - Right-click a commit for options like Cherry-pick or Revert


## 3. Making Your First Commit

A commit is a snapshot of your project at a specific point in time. Let's create a new file and commit it to the repository.

### Step 1: New File Detected

After creating `hello.py`, PyGitMerge detects it as a new untracked file. The file appears in the **Unstaged Changes** section with a green 'A' (for Added) indicator.

![New File Detected](images/06_new_file_unstaged.png)

### Step 2: Stage the File

Click the **+** button next to the file (or select it and press **Ctrl+A**) to stage it. Staged files move to the **Staged Changes** section and will be included in the next commit.

![Stage the File](images/07_file_staged.png)

> **Tips:**
> - You can stage all files at once with the 'Stage All' button
> - Double-click a file to see what changed

### Step 3: Commit Created

After entering a commit message and clicking **Commit**, your changes are saved. The History tab now shows your new commit at the top.

![Commit Created](images/08_commit_created.png)

> **Tips:**
> - Write meaningful commit messages that describe WHY you made the change
> - The first line should be a short summary (50 chars or less)


## 4. Working with Branches

Branches let you work on different features or fixes in isolation. The main branch (usually called 'main') contains your stable code.

### Step 1: Branch Panel

The Branch Panel on the left shows all local and remote branches. The current branch is highlighted. Right-click to see available actions.

![Branch Panel](images/09_branch_panel.png)

### Step 2: Create a New Branch

Right-click in the Branch Panel and select **Create Branch**. Enter a descriptive name like `feature/add-goodbye`. The new branch is created and checked out automatically.

![Create a New Branch](images/10_new_branch_created.png)

> **Tips:**
> - Use prefixes like feature/, bugfix/, hotfix/ to organize branches
> - Branch names cannot contain spaces - use hyphens instead


## 5. Making Changes in a Branch

Now let's make some changes in our feature branch, then switch back to main and make different changes there.

### Step 1: Commit in Feature Branch

We've added `goodbye.py` and committed it to our feature branch. This commit only exists in the `feature/add-goodbye` branch.

![Commit in Feature Branch](images/11_feature_branch_commit.png)

### Step 2: Switch Back to Main

Double-click **main** in the Branch Panel to switch branches. Notice that `goodbye.py` disappears - it only exists in the feature branch!

![Switch Back to Main](images/12_switched_to_main.png)

> **Tips:**
> - Always commit or stash your changes before switching branches
> - PyGitMerge will warn you if you have uncommitted changes

### Step 3: Different Changes in Main

We've updated `main.py` in the main branch. Now the two branches have diverged - each has changes the other doesn't have.

![Different Changes in Main](images/13_main_branch_commit.png)


## 6. Merging Branches

When your feature is complete, you merge it into the main branch. This combines the changes from both branches.

### Step 1: Start the Merge

Make sure you're on the **main** branch (the branch you want to merge INTO). Right-click **feature/add-goodbye** and select **Merge into main**.

![Start the Merge](images/14_before_merge.png)

### Step 2: Merge Complete

The merge was successful! The History now shows the merge commit, which combines both branches. Notice how the graph shows the branches joining together.

![Merge Complete](images/15_after_merge.png)

> **Tips:**
> - The merge commit has two parent commits - one from each branch
> - You can delete the feature branch after merging


## 7. Resolving Merge Conflicts

Sometimes Git can't automatically merge changes because both branches modified the same lines. This is called a merge conflict.

### Step 1: Conflicting Changes

We've created a situation where both branches modified the `greet()` function in `utils.py` differently. When we try to merge, Git won't know which version to keep.

![Conflicting Changes](images/16_before_conflict_merge.png)

### Step 2: Conflict Detected

PyGitMerge shows the conflicted file in the Changes tab with a special conflict indicator. The file contains conflict markers that show both versions of the conflicting code.

![Conflict Detected](images/17_merge_conflict_detected.png)

### Step 3: Resolve the Conflict

To resolve the conflict:

1. Double-click the conflicted file to open the **Merge Editor**
2. The editor shows three panels: **Ours** (main), **Base** (common ancestor), and **Theirs** (feature)
3. Choose which changes to keep using the **Accept** buttons
4. Or edit the result manually in the bottom panel
5. Click **Save** when done

![Resolve the Conflict](images/18_conflict_in_changes.png)

> **Tips:**
> - Use keyboard shortcuts: Alt+1 (Ours), Alt+2 (Theirs), Alt+3 (Both)
> - Alt+Up/Down navigates between conflicts

### Step 4: Conflict Resolved

After resolving all conflicts and committing, the merge is complete. The History shows the merge commit, and both branches' changes are now combined in main.

![Conflict Resolved](images/19_conflict_resolved.png)


## 8. Rebasing

Rebase is an alternative to merge that creates a linear history. It 'replays' your commits on top of another branch.

### Step 1: Before Rebase

We have a feature branch with two commits. We want to rebase it onto main to create a cleaner, linear history.

![Before Rebase](images/20_before_rebase.png)

### Step 2: Start Rebase

Right-click the target branch (main) and select **Rebase Current onto This**. This will replay your feature branch commits on top of main.

![Start Rebase](images/21_rebase_menu.png)

> **Tips:**
> - Never rebase commits that have been pushed to a shared remote
> - Rebase creates new commit hashes - the commits are recreated

### Step 3: Rebase Complete

After rebasing, the commits appear as if they were made directly on main. This creates a cleaner, linear history without merge commits.

![Rebase Complete](images/22_after_rebase.png)


## 9. Working with Tags

Tags mark specific points in history, typically used for release versions like v1.0.0 or v2.1.0.

### Step 1: Tags in Branch Panel

Tags appear in the Branch Panel below the branches. Right-click to create a new tag or manage existing ones.

![Tags in Branch Panel](images/23_tags_section.png)

### Step 2: Create a Tag

Right-click in the Tags section and select **Create Tag**. Enter a name (like `v1.0.0`) and optionally a message. The tag now appears in the list.

![Create a Tag](images/24_tag_created.png)

> **Tips:**
> - Use semantic versioning: MAJOR.MINOR.PATCH
> - Annotated tags (with messages) are recommended for releases


## 10. Using Stash

Stash lets you temporarily save uncommitted changes, switch branches to do something else, then come back and restore your work.

### Step 1: Uncommitted Changes

You're working on something but need to switch branches urgently. You don't want to commit unfinished work, but you also don't want to lose it.

![Uncommitted Changes](images/25_uncommitted_changes.png)

### Step 2: Stash Your Changes

Go to **Git → Stash** (or press **Ctrl+Shift+S**). Enter an optional message describing what you were working on, then click **Stash**.

![Stash Your Changes](images/26_stash_menu.png)

### Step 3: Changes Stashed

Your working directory is now clean - the changes are safely stored in the stash. You can now switch branches freely.

![Changes Stashed](images/27_after_stash.png)

> **Tips:**
> - You can have multiple stashes
> - Use 'Stash → Apply' to restore changes while keeping the stash
> - Use 'Stash → Pop' to restore and remove the stash


## 11. Exploring History

The History view lets you browse all commits, compare changes, and understand how your project evolved.

### Step 1: Browse Commits

The History tab shows all commits with their message, author, and date. Click on a commit to see details and the files that were changed.

![Browse Commits](images/28_history_overview.png)

### Step 2: View Commit Details

When you select a commit, the details panel shows the full commit message, author information, and a list of all changed files.

![View Commit Details](images/29_commit_details.png)

> **Tips:**
> - Double-click a file to see the diff
> - Right-click a commit for actions like Cherry-pick or Revert

### Step 3: Compare Commits

To compare two commits, **Ctrl+Click** to select both, then right-click and choose **Compare**. This shows all differences between those two points.

![Compare Commits](images/30_compare_commits.png)


## 12. Summary

Congratulations! You've learned the essential Git operations with PyGitMerge.

### Step 1: What You've Learned

In this tutorial, you've learned how to:

- **Open repositories** and navigate the interface
- **Make commits** by staging and committing changes
- **Work with branches** - create, switch, and delete
- **Merge branches** and resolve conflicts
- **Use rebase** for cleaner history
- **Create tags** for releases
- **Use stash** to save work temporarily
- **Explore history** and compare commits

Keep practicing these skills, and Git will become second nature!

![What You've Learned](images/31_final_state.png)


---

## Next Steps

Congratulations! You've completed the PyGitMerge tutorial. Here are some resources to continue learning:

- [Keyboard Shortcuts](../keyboard-shortcuts.md) - Speed up your workflow
- [Branch Management](../features/branches.md) - Advanced branching
- [Merge Editor](../features/merge-editor.md) - Conflict resolution details

*Happy coding with PyGitMerge!*
