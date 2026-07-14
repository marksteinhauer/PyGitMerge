# Getting Started with PyGitMerge

This guide will help you get up and running with PyGitMerge in just a few minutes.

## Opening a Repository

### Option 1: Open an Existing Repository

1. Click **File → Open Repository** (or press `Ctrl+O`)
2. Navigate to a folder that contains a Git repository
3. Click **Select Folder**

The repository will load, showing you the current state of your files.

### Option 2: Clone a Remote Repository

1. Click **File → Clone Repository**
2. Enter the repository URL (e.g., `https://github.com/user/repo.git`)
3. Choose where to save the repository on your computer
4. Click **Clone**

### Option 3: Initialize a New Repository

Starting a new project from scratch?

1. Click **File → Initialize Repository** (or press `Ctrl+Shift+N`)
2. Select an empty folder (or existing project folder)
3. Click **Select Folder**

This creates a new Git repository in that folder, ready for your first commit.

## Understanding the Interface

PyGitMerge's main window has several key areas:

### Left Sidebar
- **Repositories Panel** - Quick access to recently opened repositories (toggle with `Ctrl+Shift+R`)
- **Branches** - See and switch between branches, with search/filter functionality
- **Stashes** - Access temporarily saved work

### Center Panel
- **Changes Tab** - See modified files, stage changes, write commit messages
- **History Tab** - Browse past commits
- **Files Tab** - Browse and edit repository files

### Bottom Panel
- **Git Commands** - See executed Git commands (toggle with `Ctrl+G`)

### Status Bar
- Shows the current branch and repository path

## Making Your First Commit

1. **Make changes** to files in your project using your favorite editor
2. **Return to PyGitMerge** - You'll see changed files in the Changes tab
3. **Stage files** - Check the boxes next to files you want to include
4. **Write a message** - Describe what you changed and why
5. **Click Commit** - Your changes are now saved in Git history

## Common Tasks

### Switching Branches

1. Find the branch in the left sidebar
2. Double-click to switch to it
3. Your files will update to match that branch

### Pulling Updates

To get the latest changes from a remote repository:
- Click **Git → Pull** or press `Ctrl+Shift+L`

### Pushing Your Work

To share your commits with others:
- Click **Git → Push** or press `Ctrl+Shift+P`

## Next Steps

- Learn about [branches](concepts/branches.md) and why they're useful
- Understand how to [resolve conflicts](concepts/conflicts.md) when they happen
- Explore [keyboard shortcuts](keyboard-shortcuts.md) to work faster

### Right Sidebar
- **Assistant** - Integrated help for Git and PyGitMerge (toggle with `Ctrl+Shift+A`)

## Need Help?

- **Assistant** - Press `Ctrl+Shift+A` for the integrated assistant that answers all your PyGitMerge questions
- Press `F1` anytime to open this help system
- Look for the `?` buttons near UI elements for context-specific help
- Check [Troubleshooting](troubleshooting/common-issues.md) for common issues
