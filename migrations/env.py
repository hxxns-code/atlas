from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool

from end.database import Base, DATABASE_URL

# Import all models so SQLAlchemy registers their tables.
from end.database_models import (
    Organization,
    User,
    Package,
    Feature,
    PackageFeature,
    Subscription,
    CreditLedger,
    Payment,
    AuditLog,
    Session,
)

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Make Atlas models visible to Alembic.
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Generate migration SQL without opening a database connection."""

    context.configure(
        url=DATABASE_URL.render_as_string(hide_password=False),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Connect to Atlas PostgreSQL and run migrations."""

    connectable = create_engine(
        DATABASE_URL,
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()

    connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()