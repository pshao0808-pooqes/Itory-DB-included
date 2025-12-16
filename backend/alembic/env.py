import sys
import os
from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context

# ----------------------------------------------------------------------
# 1) project 루트 경로 추가 (models, database import 가능하게)
# ----------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

# ----------------------------------------------------------------------
# 2) Alembic Config
# ----------------------------------------------------------------------
config = context.config

# Interpret logging settings from alembic.ini
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ----------------------------------------------------------------------
# 3) SQLAlchemy Base 및 모델 import
# ----------------------------------------------------------------------
from database import Base, DATABASE_URL

# 모든 모델 import (Alembic 자동 인식)
from models.user import User
from models.kid import Kid
from models.tale import Tale
from models.story_session import StorySession
from models.final_video import FinalVideo
from models.user_created_video import UserCreatedVideo

target_metadata = Base.metadata

# ----------------------------------------------------------------------
# 4) Offline mode migration
# ----------------------------------------------------------------------
def run_migrations_offline():
    """Run migrations in 'offline' mode."""
    context.configure(
        url=DATABASE_URL,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

# ----------------------------------------------------------------------
# 5) Online mode migration
# ----------------------------------------------------------------------
def run_migrations_online():
    """Run migrations in 'online' mode."""
    configuration = config.get_section(config.config_ini_section)
    configuration['sqlalchemy.url'] = DATABASE_URL

    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

# ----------------------------------------------------------------------
# 6) 실행 분기
# ----------------------------------------------------------------------
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
