from __future__ import annotations

import os
from typing import Iterable

import psycopg


def get_conn() -> psycopg.Connection:
    database_url = os.environ["DATABASE_URL"]
    return psycopg.connect(database_url)


def execute_many(sql: str, rows: Iterable[tuple]) -> None:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.executemany(sql, rows)
        conn.commit()
