# Security Policy

## Supported Versions

Security fixes are provided for the latest released version of PyGitMerge.
Please make sure you are on the most recent release before reporting an issue.

| Version | Supported          |
| ------- | ------------------ |
| Latest release | :white_check_mark: |
| Older releases | :x:        |

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

Instead, report them privately using GitHub's
[**Private vulnerability reporting**](https://github.com/andreasfreyer/PyGitMerge/security/advisories/new)
(Security tab → "Report a vulnerability").

When reporting, please include:

- A description of the vulnerability and its impact
- Steps to reproduce (proof-of-concept if possible)
- Affected version(s) and platform
- Any suggested mitigation, if known

### What to expect

- We aim to acknowledge new reports within a few days.
- We will keep you informed about the progress towards a fix.
- We will credit you in the release notes once a fix is published, unless you
  prefer to remain anonymous.

## Scope

PyGitMerge is a desktop application that operates on local Git repositories and
talks to Git remotes you configure. Relevant security-sensitive areas include:

- Handling of credentials and SSH keys
- Execution of Git subprocesses and shell arguments
- Parsing of untrusted repository content (diffs, commit metadata, file names)

Thank you for helping keep PyGitMerge and its users safe.
