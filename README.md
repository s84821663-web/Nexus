# NEXUS
Understand. Simulate. Predict. Evolve.

**Status: early front-end prototype.** All data is sample data. There is no backend, database, authentication or real repository analysis yet.

## What works
- Dashboard, Python imports, commit history and a simple secret scan for your local repository
- Trace viewer for JSON files, JSON report download
- Service-failure demo (simulation only)

## Run
Needs Python 3.8+ and Git.

    python analyze.py /path/to/your/repo

Then open `index.html`. Without `data.js`, the page shows sample data.
`data.js` holds file names and commit messages, so it is git-ignored.

## Not included
Login, database, server, Docker chaos engine, AI features.
