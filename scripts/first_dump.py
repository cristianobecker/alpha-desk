from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from typing import Any




def payload_hash(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def fetch_coingecko_markets(vs_currency: str = "usd", per_page: int = 100) -> list[dict[str, Any]]:
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {"vs_currency": vs_currency, "order": "market_cap_desc", "per_page": per_page, "page": 1}
    import httpx
    with httpx.Client(timeout=30) as client:
        r = client.get(url, params=params)
        r.raise_for_status()
        return r.json()


def fetch_x_followers(user_id: str, bearer_token: str, max_pages: int = 10) -> list[dict[str, Any]]:
    followers: list[dict[str, Any]] = []
    pagination_token = None
    headers = {"Authorization": f"Bearer {bearer_token}"}
    base_url = f"https://api.x.com/2/users/{user_id}/followers"

    import httpx
    with httpx.Client(timeout=30, headers=headers) as client:
        for _ in range(max_pages):
            params = {
                "max_results": 1000,
                "user.fields": "created_at,description,public_metrics,verified,location,url",
            }
            if pagination_token:
                params["pagination_token"] = pagination_token
            resp = client.get(base_url, params=params)
            resp.raise_for_status()
            body = resp.json()
            followers.extend(body.get("data", []))
            pagination_token = body.get("meta", {}).get("next_token")
            if not pagination_token:
                break
    return followers


def store_events(source_name: str, event_type: str, events: list[dict[str, Any]], entity_key: str | None = None) -> int:
    now = datetime.now(timezone.utc)
    rows = []
    for event in events:
        entity_id = event.get(entity_key) if entity_key else None
        rows.append(
            (
                source_name,
                event_type,
                entity_id,
                now,
                json.dumps(event),
                payload_hash(event),
            )
        )
    from app.db import execute_many
    execute_many(
        """
        INSERT INTO raw_event (source_name, event_type, entity_id, event_ts, payload, payload_hash)
        VALUES (%s, %s, %s, %s, %s::jsonb, %s)
        ON CONFLICT (source_name, payload_hash) DO NOTHING
        """,
        rows,
    )
    return len(rows)


def store_quality_metric(source_name: str, metric_name: str, metric_value: float, context: dict[str, Any]) -> None:
    from app.db import execute_many
    execute_many(
        """
        INSERT INTO quality_metric (source_name, metric_name, metric_value, context)
        VALUES (%s, %s, %s, %s::jsonb)
        """,
        [(source_name, metric_name, metric_value, json.dumps(context))],
    )


def main() -> None:
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except Exception:
        pass

    cg_data = fetch_coingecko_markets(per_page=100)
    stored_cg = store_events("coingecko", "market_snapshot", cg_data, entity_key="id")
    store_quality_metric("coingecko", "records_fetched", float(stored_cg), {"dataset": "coins/markets"})
    print(f"Coingecko dump complete: fetched={stored_cg}")

    bearer = os.getenv("X_BEARER_TOKEN")
    user_id = os.getenv("X_USER_ID")
    if bearer and user_id:
        followers = fetch_x_followers(user_id=user_id, bearer_token=bearer, max_pages=40)
        stored_x = store_events("x", "follower_profile_snapshot", followers, entity_key="id")
        store_quality_metric("x", "followers_fetched", float(stored_x), {"user_id": user_id})
        print(f"X dump complete: followers fetched={stored_x}")
    else:
        print("X dump skipped: configure X_BEARER_TOKEN and X_USER_ID in .env")


if __name__ == "__main__":
    main()
