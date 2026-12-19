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
- Python AST-based structural analysis
- Detection of added, removed and modified functions
- Detection of class and import additions and removals
- Identification of overlapping function changes
- Python syntax error detection
- Detection of formatting-only function changes

## Planned Features
- AI-assisted conflict resolution
- Candidate comparison
- Isolated test execution
- Interactive dashboard

## Getting Started
Create a Python virtual environment and install the dependencies from `requirements.txt`.
Run MergeGuard using:
```bash
`python -m backend.main /path/to/repository`
```
To inspect the conflicting source code:
```bash
python -m backend.main /path/to/repository --details
```
### Structural Analysis

Analyse Python merge conflicts:

```bash
python -m backend.main /path/to/repository --analyze
```

Combine source extraction and structural analysis:

```bash
python -m backend.main /path/to/repository --details --analyze
```
## Testing
`python -m pytest -v`

## Project Status
Early development — MVP in progress.

## Author
Aarush Goyal