# Repositories

A **repository** is a project managed by Git. It contains your files and the complete history of all changes ever made.

## What's in a Repository?

### Your Files
The actual files you're working on - code, documents, images, etc.

### The .git Folder
A hidden folder called `.git` that stores:
- Complete history of all changes
- Branch information
- Configuration settings
- Connection info for remote repositories

> **Note:** Never modify the `.git` folder directly. Let Git (or PyGitMerge) manage it.

## Types of Repositories

### Local Repository
A repository on your computer. You have full access to all files and history.

### Remote Repository
A repository on a server (like GitHub, GitLab, or Bitbucket). Used for:
- Backup
- Sharing with others
- Collaboration

Most workflows use both: you work in a local repository and sync with a remote.

## Working with Repositories in PyGitMerge

### Opening an Existing Repository
1. **File → Open Repository** (`Ctrl+O`)
2. Navigate to the folder containing the repository
3. Select the folder and click Open

PyGitMerge will recognize it as a Git repository if it contains a `.git` folder.

### Cloning a Remote Repository
To get a copy of someone else's repository:
1. **File → Clone Repository**
2. Enter the URL (e.g., `https://github.com/user/project.git`)
3. Choose where to save it
4. Click Clone

This downloads the repository to your computer.

### Creating a New Repository
To start tracking a new project:
1. **File → Initialize Repository**
2. Choose the folder for your project
3. Click Initialize

Git will start tracking changes in that folder.

## Repository States

Files in a repository can be in several states:

| State | Meaning |
|-------|---------|
| **Untracked** | New file, Git doesn't know about it yet |
| **Modified** | Changed since last commit |
| **Staged** | Marked to be included in next commit |
| **Committed** | Safely stored in Git history |

The Changes view in PyGitMerge shows you exactly which files are in which state.

## Best Practices

### One Project Per Repository
Keep each project in its own repository. Don't mix unrelated code.

### Don't Track Generated Files
Avoid tracking files that can be regenerated (like compiled code). Use a `.gitignore` file to exclude them.

### Commit Often
Make small, frequent commits rather than large, infrequent ones.

## Next Steps

- Learn about [commits](commits.md) - saving your changes
- Understand [branches](branches.md) - parallel development
- Explore [remote repositories](remotes.md) - backup and collaboration
