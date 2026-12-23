# Team Git workflow

The project was already running before this repository was created. Initial commits record the actual import and repository preparation; they are not historical claims about who developed which feature.

## Publish the private repository

1. Open this extracted folder in VS Code (the hidden .git folder must be present).
2. Sign in to your own GitHub account and select **Source Control → Publish to GitHub**.
3. Choose a **private** repository named BookTrack-T18.
4. In GitHub repository Settings → Collaborators, invite your three actual teammates using their GitHub usernames.
5. Teammates accept invitations and clone the repository. Use your individual GitHub identities for actual work.

Before publishing, review all files. The repository excludes local environment files, private keys, Python virtual environments, caches, and local dumps. Demo accounts in the source are not actual account credentials. Do not copy personal database exports into the repository.

## Working on a real change

    git pull --ff-only
    git switch -c feature/short-purpose
    # Make the actual change and test it.
    git status
    git add <changed-files>
    git commit -m "Describe the actual change"
    git push -u origin feature/short-purpose

Create a pull request and merge it after review. Do not fabricate previous work, backdate commits, impersonate teammates, or create empty commits just to reach a count. Set your own Git identity before doing real work. A private repo still needs explicit collaborator access.

## Proposed remaining work (confirm with each teammate)

These are suggestions for genuine, reviewed changes, not completed tasks or promised commit messages.

- Frontend: verify responsive layout; improve visible request-in-progress feedback; review form accessibility; fix observed UI bugs; document frontend test evidence.
- Backend: add tests for any uncovered validation and permission paths; check error responses; document API examples; correct any observed defects; review configuration and deployment limitations.
- Database/testing: verify the ER diagram and normalization; validate test database setup; run and record functional checks; capture unit test output; record defects and retests.
- Documentation/presentation: finalize SRS; complete design report and diagrams; compile test results; add actual teammate names and responsibilities; rehearse and document final live-demo steps.

Keep commits focused on changes actually made. Check history with `git log --oneline` and authors with `git shortlog -sn --all`. A history of 20 commits alone does not demonstrate that every member contributed.
