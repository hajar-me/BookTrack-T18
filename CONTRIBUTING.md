# BookTrack — Team Contribution Guide

## Repository Information

- Project: BookTrack (T-18)
- Group: 23
- Repository owner: Ennaji Hajar
- Main branch: main
- Visibility: Private

Repository: https://github.com/hajar-me/BookTrack-T18

## Team Responsibilities

| Member | GitHub | Responsibility |
| --- | --- | --- |
| Princess A Vincent | PrincessAVincent | Frontend development and interface design |
| Hallyyeva Aknur | hallyyeva2606-afk | Frontend development, JavaScript and testing documentation |
| Ennaji Hajar | hajar-me | Backend development, authentication, user management and database integration |
| Githuki Mark Gachoka | Rannnisfootstool | Backend development, club management, reading records and database design |

All four members have access to the shared repository.

## Getting Started

Each team member should clone the repository:

```bash
git clone https://github.com/hajar-me/BookTrack-T18.git
```

Open the BookTrack project folder in VS Code and follow the instructions in [START_HERE.md](START_HERE.md).

## Development Workflow

Before making changes, synchronize the local repository:

```bash
git pull
```

Create a separate branch for a feature or improvement:

```bash
git switch -c feature/feature-name
```

After completing and testing the changes:

```bash
git add .
git commit -m "Describe the completed change"
git push -u origin feature/feature-name
```

Create a pull request and request a review from another team member before merging.

## Contribution Guidelines

- Each member is responsible for reviewing and testing their assigned components.
- Commit messages should clearly describe the changes made.
- Members should commit their own work using their individual GitHub accounts.
- Test relevant functionality before submitting changes.
- Coordinate shared changes to avoid conflicts.
- Keep the existing development history intact.
- Follow the development acknowledgments in [README.md](README.md).

## Security and Configuration

Do not upload private or generated files, including:

- Local environment files containing credentials.
- Python virtual environments.
- Personal database exports.
- Temporary files and cache directories.
- Passwords, private keys or authentication tokens.

Use the provided sample configuration and database scripts for local development.

## Testing and Documentation

Each member should verify their assigned functionality and record their results in [TEAM_REVIEW.md](docs/TEAM_REVIEW.md).

The final project includes:

- D1 — Software Requirements Specification.
- D2 — System Design and Development Report.
- D3 — Test Report.
- D4 — Project Presentation.
- D5 — Complete Source Code.

All members should review the final deliverables before submission.

## Final Submission

The project coordinator is responsible for integrating reviewed changes, verifying the complete application, organizing the final submission package and providing repository access to the instructor.