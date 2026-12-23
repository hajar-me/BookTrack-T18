# Team Git workflow

## Repository setup

The BookTrack project was imported after the initial version was working. The history includes the imported baseline and AI-assisted changes. New work should be committed by the person performing and reviewing it.

1. Run Publish_GitHub.bat to create the private repository, or use VS Code's Source Control to publish it.
2. From the repository Settings → Collaborators, invite PrincessAVincent, hallyyeva2606-afk and Rannnisfootstool (confirm the spelling against their profiles). Arrange access for the instructor. Each member must accept the invitation.

   Planned private repository: https://github.com/hajar-me/BookTrack-T18 (not published yet).
3. Each member clones the repository after accepting the invitation and configures Git using their own name and GitHub-associated email. Do not copy another member’s identity or rewrite the existing history to assign work to others.

## Making a change

Create a branch for one feature or fix:

```bash
git pull --ff-only
git switch -c feature/short-purpose
```

After reviewing and testing the change:

```bash
git status
git add <changed-files>
git commit -m "Describe the change"
git push -u origin feature/short-purpose
```

Open a pull request and ask a teammate to review it before merging.

Keep the environment file, virtual environment, personal database exports and real credentials outside Git. Only the sample configuration and demo data belong in the repository.

## Group review

Use docs/TEAM_REVIEW.md to agree on the remaining review tasks. Each member should test their assigned part, record the result and commit meaningful changes. Check the history with:

```bash
git log --oneline
git shortlog -sn --all
```

The course requires at least 20 meaningful commits and individual participation.
