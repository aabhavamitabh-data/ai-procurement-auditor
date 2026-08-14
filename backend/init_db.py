from backend.database import Base, engine
from backend.models import Supplier

Base.metadata.create_all(bind=engine)

print("Database created successfully!")
