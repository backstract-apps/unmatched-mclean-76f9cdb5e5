

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-07dcae49dedc4724a20bf21c83a4c30c-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEzMjYwODIsInAiOnsicm9hIjp7Im5zIjpbIjAxOWViZjRlLWU3MDEtN2U1NC04ZDllLTk4ODA5NDU0Mzk0YiJdfSwicnciOnsibnMiOlsiMDE5ZWJmNGUtZTcwMS03ZTU0LThkOWUtOTg4MDk0NTQzOTRiIl19fSwicmlkIjoiYzAwM2JjNTAtYjgyYi00ZjczLTk0YWEtYTY4MDQ0MWJkOWU4In0.4qmXqUVevYk-H70jHImzQUvkI8T-CwQ5ICF0J2fFgvrwhT6a5Sn14HcGVAPvoHgD0VcNBFJ4v1U3c5fJPn2bBQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

