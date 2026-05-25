from pathlib import Path

from app.db import get_conn


def main() -> None:
    schema = Path("app/schema.sql").read_text()
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(schema)
        conn.commit()
    print("Database initialized.")


if __name__ == "__main__":
    main()
