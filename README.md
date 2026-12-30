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
- Gemini-powered merge conflict resolution
- Multiple AI-generated resolution candidates
- Candidate explanations and risk identification
- Automated candidate syntax checks
- Explicit consent before external AI processing
- Mocked AI testing without API usage
- Independent local evaluation of AI-generated candidates
- AST-based function change preservation analysis
- Detection of unrelated function modifications
- Overlapping function change detection
- Candidate scoring with detailed breakdowns
- Automatic candidate ranking with tie handling
- Manual review requirements

## Planned Features
- Isolated test execution
- Interactive dashboard

## Getting Started
Create a Python virtual environment and install the dependencies from `requirements.txt`.
Run MergeGuard using:
```bash
python -m backend.main /path/to/repository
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
### AI Conflict Resolution

Install the project dependencies and copy the example
environment file:

```bash
pip install -r requirements.txt
cp .env.example .env
```

Configure your Gemini API key and model inside `.env`.

Generate resolution candidates:

```bash
python -m backend.main /path/to/repository --resolve --approve-ai
```

### Privacy

Conflict detection, extraction and AST analysis run locally.

AI resolution requires explicit approval because conflicting
source code is transmitted to Google's Gemini API.

Generated candidates are suggestions and do not automatically
modify repository files.
## Testing
`python -m pytest -v`

### Candidate Evaluation

MergeGuard independently evaluates generated candidates
using a heuristic scoring system out of 100:

- Syntax validity: 30 points
- OURS change preservation: 25 points
- THEIRS change preservation: 25 points
- Structural integrity: 20 points

Candidates with equal scores receive equal ranks.
Invalid candidates are excluded from ranking.

Scores measure structural preservation, not functional
correctness. All candidates require manual review.

The current evaluator focuses on top-level Python
functions and does not fully evaluate class methods,
imports or global variables.

### Functional Validation

MergeGuard evaluates resolution candidates inside
restricted Docker containers using temporary
repository snapshots.

Features:
- Independent candidate execution
- Python unittest discovery
- Execution timeout protection
- CPU, memory and process restrictions
- Disabled container networking
- Read-only repository snapshots
- Validation-aware candidate ranking

Usage:

    python -m backend.main examples/demo_repo --resolve --approve-ai --validate

Requirements:
- Docker Desktop or Docker Engine
- python:3.14-slim Docker image

Current limitations:
- Supports controlled Python repositories using unittest.
- External project dependencies are not supported.
- Test results do not guarantee functional correctness.
- Docker isolation and test reporting require further
  hardening before executing arbitrary untrusted code.
- All resolutions require manual developer review.

## Safe Resolution Management

MergeGuard supports manually approved conflict resolution with persistent backups and Git-aware rollback.

### Features

- Interactive candidate selection and code review.
- Explicit approval before applying or staging changes.
- SHA-256 integrity checks and stale conflict detection.
- Automatic backups of original conflicted files.
- Restoration of original Git index entries.
- Persistent resolution history using local JSON storage.
- Rollback of both staged and unstaged resolutions.

### Interactive Resolution

```bash
python -m backend.main /path/to/repo --resolve --approve-ai --validate --interactive
```

Review the generated candidates, select a resolution and explicitly confirm application and staging.

### Resolution History

```bash
python -m backend.main /path/to/repo --history
```

### Rollback

```bash
python -m backend.main /path/to/repo --rollback RESOLUTION_ID
```

Backups and resolution records are stored locally inside `.mergeguard/`.

### Testing

```bash
python -m pytest tests/ -v
```

The project currently contains 80 passing automated tests covering conflict detection, AST analysis, candidate generation, structural ranking, Docker validation, backup management and resolution rollback.

### Current Limitations

- Resolution management currently supports ordinary Python files during standard two-branch merges.
- Structural scores and passing tests do not guarantee semantic correctness.
- File, index and metadata updates are not fully transactional.
- Concurrent Git operations are not fully protected against.
- MergeGuard remains an experimental prototype intended for trusted test repositories.

## Project Status
Early development — MVP in progress.

## Author
Aarush Goyal