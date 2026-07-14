# What is Git?

Git is a **version control system** - a tool that tracks changes to your files over time.

## Why Use Version Control?

Imagine you're writing a document. Without version control, you might:
- Save copies like `report_v1.doc`, `report_v2.doc`, `report_final.doc`, `report_final_FINAL.doc`
- Lose track of which version has which changes
- Struggle to undo mistakes
- Have difficulty working with others on the same files

Git solves all of these problems.

## What Git Does For You

### Tracks Every Change
Git remembers every change you make. You can always go back to any previous version.

### Explains Why Changes Were Made
Each set of changes (called a "commit") includes a message explaining what was done and why.

### Enables Collaboration
Multiple people can work on the same project. Git helps merge everyone's work together.

### Creates Safety Nets
Made a mistake? Git makes it easy to undo changes, compare versions, and recover lost work.

## Key Concepts

### Repository
A **repository** (or "repo") is a project tracked by Git. It contains all your files plus the complete history of changes.

### Commit
A **commit** is a snapshot of your files at a specific point in time. Think of it as a save point in a video game - you can always return to it.

### Branch
A **branch** is a separate line of development. You might have a main branch for stable code and feature branches for work in progress.

### Remote
A **remote** is a copy of your repository stored on a server (like GitHub). This enables backup and collaboration.

## Git vs. PyGitMerge

**Git** is the underlying technology that tracks changes. It's normally used through command-line commands like `git commit` or `git push`.

**PyGitMerge** is a graphical interface for Git. Instead of typing commands, you use buttons, menus, and visual tools. The power of Git, made accessible.

## Next Steps

- Learn about [repositories](repositories.md) in more detail
- Understand how [commits](commits.md) work
- Explore [branches](branches.md) and why they're useful
