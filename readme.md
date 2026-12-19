# Earned100

Earned100 helps people build momentum through goals, progress tracking, achievement scoring, and consistency.

## Current Features

- Users
- Goals
- Progress
- Momentum API

## Stack

- Linux Mint XFCE
- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- GitHub

## Earned100 Score

The public assessment (`/assessment`) and results page (`/results`) use
`app/scoring.py`, the single source of truth for the questions, answer
choices, points (0 to 100) and next-step advice. The page HTML lives in
`app/pages.py`. Answers on the public pages are used only to calculate the
score and are not stored; score history is kept in the visitor's own browser.

## Tests

```
python -m unittest discover tests
```

## Owner-only pages

Pages that read or change saved data (users, posts, comments, saved answers,
score history, dashboard, goals) need the `ADMIN_API_KEY` environment variable
to be set and the same value sent in the `X-Admin-Key` header. Without the key
they answer "Not Found". See `app/security.py`.
