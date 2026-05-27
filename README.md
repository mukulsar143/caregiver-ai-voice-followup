# Caregiver Health Form Follow-Up

[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com)
[![MySQL](https://img.shields.io/badge/mysql-%2300f.svg?style=for-the-badge&logo=mysql&logoColor=white)](https://www.mysql.com/)
[![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)

A production-grade AI Voice Calling System designed for automated healthcare follow-ups. This project demonstrates high-quality backend engineering standards using FastAPI, Vapi (AI Voice), OpenAI (Transcript Analysis), and MySQL/SQLAlchemy.

---

## 🏗️ Architecture

The project follows a **Layered Architecture** with strict separation of concerns, ensuring high maintainability and scalability.

```mermaid
graph TD
    A[Admin API] --> B[Call Service]
    V[Vapi Webhook] --> B
    B --> C[Vapi Client]
    B --> D[OpenAI Client]
    B --> E[Repositories]
    E --> F[(Database)]
    S[Background Scheduler] --> B
```

- **API Layer**: Thin controllers for request validation and response formatting.
- **Service Layer**: Orchestrates business logic, external integrations, and retries.
- **Repository Layer**: Encapsulates database access and complex queries.
- **Integration Layer**: Clean boundaries for 3rd-party providers (Vapi, OpenAI).
- **Scheduler**: Automated background retry mechanism with dead-letter handling.

---

## 🚀 Key Features

- **Outbound AI Voice Calling**: Managed outbound calling via Vapi.
- **Transcript Analysis**: Automated classification of caregiver responses using OpenAI GPT-4.
- **Robust Retry System**: Exponential backoff (customizable) and failure tracking.
- **Production Observability**: Structured JSON logging and centralized exception handling.
- **Scalable DB Design**: Optimized queries and proper indexing for high-volume call logs.
- **Containerized**: Fully Dockerized development and production environments.

---

## 🛠️ Setup & Installation

### Prerequisities

- Python 3.10+
- MySQL (or SQLite for local dev)
- Vapi & OpenAI API Keys

### Local Quickstart

1. **Clone and Setup**:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

2. **Install Dependencies**:
   ```bash
   pip install -e .
   ```

3. **Initialize Database**:
   ```bash
   alembic upgrade head
   ```

4. **Run Server**:
   ```bash
   uvicorn app.main:app --reload
   ```

### Docker Setup

```bash
docker compose up --build
```

---

## 📡 API Flow

1. **Trigger Outbound Calls**: `POST /api/v1/calls/trigger`
2. **Handle Vapi Webhooks**: `POST /api/v1/webhooks/vapi`
3. **Analyze Results**: The system automatically classifies responses (e.g., "completed", "pending").
4. **Retry Logic**: Failed calls enter the `retry_queue` and are retried by the background scheduler.

---

## 📈 Scalability Improvements

- **Database**: Move from SQLite to MySQL/PostgreSQL (included in Docker setup).
- **Queueing**: For higher volumes, the internal scheduler can be replaced with Celery/Redis.
- **Monitoring**: Integration-ready for Prometheus/Grafana via structured logs.

---

## 🛡️ Security

- **Webhook Validation**: Secret-based validation for Vapi events.
- **Input Sanitization**: Strict Pydantic schemas for all payloads.
- **Credential Management**: No secrets committed to source.

---

Built with production thinking for modern AI architectures.
