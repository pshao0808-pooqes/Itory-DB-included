"""init schema

Revision ID: 1c639f6f1d30
Revises:
Create Date: 2025-11-28
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers
revision = "1c639f6f1d30"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():

    # USERS ---------------------------------------------------
    op.create_table(
        "users",
        sa.Column("uid", sa.String(28), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("user_type", sa.String(10), nullable=False),
        sa.Column("accept_feedback_email", sa.Boolean, nullable=False, server_default=sa.text("0")),
        sa.Column("subscription_tier", sa.String(10), nullable=False),
        sa.Column("free_trial_used", sa.Boolean, nullable=False, server_default=sa.text("0")),
        sa.Column("subscription_end_at", sa.DateTime, nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP")),
    )

    # KIDS ----------------------------------------------------
    op.create_table(
        "kids",
        sa.Column("id", sa.String(20), primary_key=True),
        sa.Column("parent_id", sa.String(28), sa.ForeignKey("users.uid"), nullable=False),
        sa.Column("kid_name", sa.String(100), nullable=False),
        sa.Column("kid_birth_date", sa.Date(), nullable=False),
        sa.Column("videos_since_last_report", sa.Integer, nullable=False, server_default="0"),
        sa.Column("gender", sa.String(10)),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP")),
    )

    # TALES ---------------------------------------------------
    op.create_table(
        "tales",
        sa.Column("id", sa.String(20), primary_key=True),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("category", sa.String(50), nullable=True),
        sa.Column("canonical_moral", sa.Text, nullable=False),
        sa.Column("age_recommendation", sa.String(10)),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP")),
    )

    # STORY_SESSIONS -----------------------------------------
    op.create_table(
        "story_sessions",
        sa.Column("id", sa.String(20), primary_key=True),
        sa.Column("user_id", sa.String(28), sa.ForeignKey("users.uid"), nullable=False),
        sa.Column("kid_id", sa.String(20), sa.ForeignKey("kids.id"), nullable=False),
        sa.Column("tale_id", sa.String(20), sa.ForeignKey("tales.id"), nullable=False),
        sa.Column("selected_style", sa.String(50), nullable=False),
        sa.Column("session_status", sa.String(20), nullable=False),
        sa.Column("current_act", sa.Integer, nullable=False),
        sa.Column("analysis_status", sa.String(20), nullable=False),
        sa.Column("video_generated", sa.Boolean, nullable=False, server_default="0"),
        sa.Column("video_generation_status", sa.String(20)),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP")),
        sa.Column("completed_at", sa.DateTime, nullable=True),
    )

    # FINAL_VIDEOS -------------------------------------------
    op.create_table(
        "final_videos",
        sa.Column("id", sa.String(20), primary_key=True),
        sa.Column("session_id", sa.String(20), sa.ForeignKey("story_sessions.id"), unique=True, nullable=False),
        sa.Column("duration_seconds", sa.Float, nullable=False),
        sa.Column("resolution", sa.String(20), nullable=False),
        sa.Column("has_watermark", sa.Boolean, nullable=False),
        sa.Column("is_free_video", sa.Boolean, nullable=False),
        sa.Column("user_subscription_tier", sa.String(10), nullable=False),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("view_count", sa.Integer, nullable=False, server_default="0"),
    )

    # USER_CREATED_VIDEOS ------------------------------------
    op.create_table(
        "user_created_videos",
        sa.Column("id", sa.String(20), primary_key=True),
        sa.Column("final_video_id", sa.String(20), sa.ForeignKey("final_videos.id"), unique=True, nullable=False),
        sa.Column("is_public", sa.Boolean, nullable=False, server_default="0"),
        sa.Column("share_code", sa.String(20), unique=True),
        sa.Column("selected_title", sa.String(255), nullable=False),
        sa.Column("selected_tags", sa.String(255), nullable=False),
        sa.Column("like_count", sa.Integer, nullable=False, server_default="0"),
        sa.Column("comment_count", sa.Integer, nullable=False, server_default="0"),
        sa.Column("is_featured", sa.Boolean, nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP")),
    )


def downgrade():
    op.drop_table("user_created_videos")
    op.drop_table("final_videos")
    op.drop_table("story_sessions")
    op.drop_table("tales")
    op.drop_table("kids")
    op.drop_table("users")
