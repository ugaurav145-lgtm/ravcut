from sqlalchemy import create_engine, text
from .config import DATABASE_URL

engine = create_engine(DATABASE_URL, pool_pre_ping=True)


def query(sql, **params):
    with engine.begin() as conn:
        result = conn.execute(text(sql), params)
        return [dict(r) for r in result.mappings()] if result.returns_rows else []
