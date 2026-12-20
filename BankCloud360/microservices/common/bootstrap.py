from .db import Base, engine
from . import models  # noqa: F401

def bootstrap():
    Base.metadata.create_all(engine)  # local demo only; use migrations in production
