"""initial schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-05-27
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial_schema"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    caregiver_status = sa.Enum("active", "inactive", "pending", name="caregiverstatus", native_enum=False)
    call_status = sa.Enum(
        "queued",
        "initiated",
        "answered",
        "missed",
        "failed",
        "voicemail",
        "completed",
        name="callstatus",
        native_enum=False,
    )
    extracted_response = sa.Enum(
        "completed",
        "pending",
        "already_submitted",
        "will_complete_later",
        "unknown",
        name="extractedresponse",
        native_enum=False,
    )
    retry_status = sa.Enum(
        "pending",
        "processing",
        "completed",
        "dead_letter",
        name="retrystatus",
        native_enum=False,
    )

    op.create_table(
        "caregivers",
        sa.Column("caregiver_id", sa.Integer(), autoincrement=True, primary_key=True),
        sa.Column("first_name", sa.String(length=100), nullable=False),
        sa.Column("last_name", sa.String(length=100), nullable=False),
        sa.Column("phone_number", sa.String(length=20), nullable=False),
        sa.Column("status", caregiver_status, nullable=False),
        sa.Column("last_call_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_caregivers_phone_number", "caregivers", ["phone_number"], unique=True)
    op.create_index(
        "ix_caregivers_status_last_call_date",
        "caregivers",
        ["status", "last_call_date"],
        unique=False,
    )

    op.create_table(
        "call_logs",
        sa.Column("call_id", sa.Integer(), autoincrement=True, primary_key=True),
        sa.Column("caregiver_id", sa.Integer(), sa.ForeignKey("caregivers.caregiver_id"), nullable=False),
        sa.Column("call_start_time", sa.DateTime(timezone=True), nullable=True),
        sa.Column("call_end_time", sa.DateTime(timezone=True), nullable=True),
        sa.Column("duration", sa.Integer(), nullable=True),
        sa.Column("call_status", call_status, nullable=False),
        sa.Column("transcript", sa.Text(), nullable=True),
        sa.Column("extracted_response", extracted_response, nullable=True),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("recording_url", sa.Text(), nullable=True),
        sa.Column("vapi_call_id", sa.Text(), nullable=True),
        sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index(
        "ix_call_logs_caregiver_created_at",
        "call_logs",
        ["caregiver_id", "created_at"],
        unique=False,
    )
    op.create_index(
        "ix_call_logs_status_created_at",
        "call_logs",
        ["call_status", "created_at"],
        unique=False,
    )
    op.create_index("ix_call_logs_vapi_call_id", "call_logs", ["vapi_call_id"], unique=True)

    op.create_table(
        "retry_queue",
        sa.Column("retry_id", sa.Integer(), autoincrement=True, primary_key=True),
        sa.Column("call_log_id", sa.Integer(), sa.ForeignKey("call_logs.call_id"), nullable=False),
        sa.Column("caregiver_id", sa.Integer(), sa.ForeignKey("caregivers.caregiver_id"), nullable=False),
        sa.Column("status", retry_status, nullable=False),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("failure_reason", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index(
        "ix_retry_queue_status_scheduled_at",
        "retry_queue",
        ["status", "scheduled_at"],
        unique=False,
    )
    op.create_index("ix_retry_queue_call_log_id", "retry_queue", ["call_log_id"], unique=False)

    op.create_table(
        "scheduler_jobs",
        sa.Column("scheduler_job_id", sa.Integer(), autoincrement=True, primary_key=True),
        sa.Column("job_name", sa.String(length=120), nullable=False),
        sa.Column("cron_expression", sa.String(length=50), nullable=True),
        sa.Column("interval_seconds", sa.Integer(), nullable=True),
        sa.Column("next_run_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("metadata_json", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_scheduler_jobs_job_name", "scheduler_jobs", ["job_name"], unique=True)
    op.create_index(
        "ix_scheduler_jobs_enabled_next_run_at",
        "scheduler_jobs",
        ["enabled", "next_run_at"],
        unique=False,
    )

    op.create_table(
        "analytics_daily",
        sa.Column("analytics_daily_id", sa.Integer(), autoincrement=True, primary_key=True),
        sa.Column("metric_date", sa.Date(), nullable=False),
        sa.Column("total_calls", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("answered_calls", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("failed_calls", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("completed_forms", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("pending_forms", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("retry_attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index(
        "ix_analytics_daily_metric_date",
        "analytics_daily",
        ["metric_date"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_analytics_daily_metric_date", table_name="analytics_daily")
    op.drop_table("analytics_daily")
    op.drop_index("ix_scheduler_jobs_enabled_next_run_at", table_name="scheduler_jobs")
    op.drop_index("ix_scheduler_jobs_job_name", table_name="scheduler_jobs")
    op.drop_table("scheduler_jobs")
    op.drop_index("ix_retry_queue_call_log_id", table_name="retry_queue")
    op.drop_index("ix_retry_queue_status_scheduled_at", table_name="retry_queue")
    op.drop_table("retry_queue")
    op.drop_index("ix_call_logs_vapi_call_id", table_name="call_logs")
    op.drop_index("ix_call_logs_status_created_at", table_name="call_logs")
    op.drop_index("ix_call_logs_caregiver_created_at", table_name="call_logs")
    op.drop_table("call_logs")
    op.drop_index("ix_caregivers_status_last_call_date", table_name="caregivers")
    op.drop_index("ix_caregivers_phone_number", table_name="caregivers")
    op.drop_table("caregivers")
