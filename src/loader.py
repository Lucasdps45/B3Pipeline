import os

from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

_engine = None


def _get_engine():
    """Create the database engine lazily, on first use.

    Creating it at import time made `import src.loader` fail whenever
    B3_DATABASE_URL was not set (e.g. in tests or CI).
    """
    global _engine
    if _engine is None:
        db_url = os.environ.get("B3_DATABASE_URL")
        if not db_url:
            raise RuntimeError(
                "B3_DATABASE_URL não definida. Configure a variável de "
                "ambiente (ou o arquivo .env) com a URL do PostgreSQL."
            )
        _engine = create_engine(db_url)
    return _engine


def load_to_db(df):
    df.to_sql(
        "acoes",
        _get_engine(),
        if_exists="append",
        index=False,
        chunksize=1000,
        method="multi",
    )
