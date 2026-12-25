import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

DATA_PATH = Path("data.json")
TZ = ZoneInfo("Europe/Istanbul")


def validate_and_clean(payload: dict) -> dict:
    today_str = datetime.now(TZ).strftime("%Y-%m-%d")

    prices = payload.get("mağaza_fiyatları", [])
    clean_prices = [
        row for row in prices
        if isinstance(row.get("normal_fiyat"), (int, float)) and row["normal_fiyat"] > 0
    ]

    campaigns = payload.get("kampanyalar", [])
    clean_campaigns = [
        camp for camp in campaigns
        if str(camp.get("bitiş_tarihi", "")) >= today_str
        and isinstance(camp.get("indirimli_fiyat"), (int, float))
        and camp["indirimli_fiyat"] > 0
    ]

    payload["mağaza_fiyatları"] = clean_prices
    payload["kampanyalar"] = clean_campaigns
    meta = payload.setdefault("meta", {})
    meta["updated_at"] = today_str
    meta["timezone"] = "Europe/Istanbul"
    meta["is_demo"] = False
    return payload


def main() -> None:
    raw = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    cleaned = validate_and_clean(raw)
    DATA_PATH.write_text(
        json.dumps(cleaned, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"data.json güncellendi -> {cleaned['meta']['updated_at']}")


if __name__ == "__main__":
    main()
