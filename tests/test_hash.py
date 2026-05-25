from scripts.first_dump import payload_hash


def test_payload_hash_stable() -> None:
    a = {"x": 1, "y": 2}
    b = {"y": 2, "x": 1}
    assert payload_hash(a) == payload_hash(b)
