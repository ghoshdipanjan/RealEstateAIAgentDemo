import json
from pathlib import Path


_PROPERTIES_PATH = Path(__file__).resolve().parent.parent / "data" / "properties.json"


def _load_listings() -> list[dict]:
    with _PROPERTIES_PATH.open("r", encoding="utf-8") as file_handle:
        return json.load(file_handle)


def get_all_listings() -> list[dict]:
    return _load_listings()


def get_listing_by_id(property_id: str) -> dict | None:
    return next((listing for listing in _load_listings() if listing["id"] == property_id), None)