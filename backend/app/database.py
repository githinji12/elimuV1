from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# TEMP SAFE MODE (no external DB)
engine = create_engine("sqlite:///./test.db", echo=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()