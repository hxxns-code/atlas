from .database import Base, engine

from .database_models import (
    Organization,
    User,
    Package,
    Feature,
    PackageFeature,
    Subscription,
    CreditLedger,
    Payment,
    AuditLog
)

Base.metadata.create_all(bind=engine)

print("Atlas database initialized successfully.")