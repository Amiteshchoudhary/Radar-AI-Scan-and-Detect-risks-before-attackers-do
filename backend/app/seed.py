"""Create DB tables in a simple way for dev/prototyping."""

from database.database import engine
from database.models import Base


def create_tables():
    Base.metadata.create_all(bind=engine)

