# MergeGuard
Intelligent Git merge conflict resolution and verification.
MergeGuard is a local-first developer tool designed to detect, analyse, resolve and validate Git merge conflicts.
Unlike traditional merge tools, MergeGuard aims to compare candidate resolutions using static analysis and automated testing before developers apply them.

## Current Features
- Three-way conflict extraction (BASE, OURS, THEIRS)
- Detailed conflict inspection through the CLI
- Git repository integration
- Automatic merge conflict detection
- Structured conflict status output
- Automated unit tests

## Planned Features
- Python AST analysis
- AI-assisted conflict resolution
- Candidate comparison
- Isolated test execution
- Interactive dashboard

## Getting Started
Create a Python virtual environment and install the dependencies from `requirements.txt`.
Run MergeGuard using:

`python -m backend.main /path/to/repository`

To inspect the conflicting source code:
```bash
python -m backend.main /path/to/repository --details
```

## Testing
`python -m pytest -v`

## Project Status
Early development — MVP in progress.

## Author
Aarush Goyal