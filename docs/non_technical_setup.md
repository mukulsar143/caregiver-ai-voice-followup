# Non-Technical Setup Guide

## What this project is

This project is a backend API service.

It helps your company:

- store caregivers
- call them through Vapi
- save call transcripts
- track who completed the form
- show summary dashboard numbers

## What you need before you run it

Install:

1. Python 3.11
2. `pip`
3. Docker
4. A Vapi account
5. Optionally an OpenAI API key

## Exact steps to run

1. Create your environment file:

```bash
cp .env.example .env
```

2. Open `.env` and fill:

- `VAPI_API_KEY`
- `VAPI_ASSISTANT_ID`
- `VAPI_PHONE_NUMBER_ID`
- `VAPI_WEBHOOK_SECRET`

Optional:

- `OPENAI_API_KEY`

3. Install the Python packages:

```bash
pip install -e .
```

4. Create the SQLite database tables:

```bash
alembic upgrade head
```

5. Start the project:

```bash
uvicorn app.main:app --reload
```

6. Open the API docs in your browser:

```text
http://127.0.0.1:8000/docs
```

## What each command means

- `cp .env.example .env`
  Creates your real config file.

- `pip install -e .`
  Installs all project libraries.

- `alembic upgrade head`
  Builds the database tables in the SQLite file.

- `uvicorn app.main:app --reload`
  Starts the backend server.

## Easiest first test

1. Open `/docs`
2. Run `POST /api/v1/caregivers`
3. Run `GET /api/v1/caregivers`
4. Run `GET /api/v1/health`

## If you want Docker instead

Run:

```bash
docker compose up --build
```

Then open:

```text
http://127.0.0.1:8000/docs
```

## If it does not work

- Wrong Python version: install Python 3.11
- Server not starting: port `8000` may already be in use
- Calls not triggering: check Vapi credentials
- Transcript analysis not working: check OpenAI API key
