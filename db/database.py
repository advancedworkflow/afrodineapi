import os

import sqlalchemy
import sqlalchemy as _sql
from sqlalchemy.ext.declarative import declarative_base
import sqlalchemy.orm as orm


DATABASE_URL = "postgresql+psycopg2://postgres:rostydoudou33@localhost:5432/afrodine"
engine = sqlalchemy.create_engine(DATABASE_URL)
SessionLocal = orm.sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
