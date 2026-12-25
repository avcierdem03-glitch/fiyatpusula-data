import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

DATA_PATH = Path("data.json")
TZ = ZoneInfo("Europe/Istanbul")


def validate_and_clean(payload: dict) -> dict:
    today_str = datetime.now(TZ).strftime("%Y-%m-%d")

    stores = payload.get("stores", [])
    for store in stores:
        store.setdefault("logo_url", "")
        catalogs = store.get("catalog_images", [])
        store["catalog_images"] = [
            c for c in catalogs
            if str(c.get("valid_to", "9999-12-31")) >= today_str
        ]

    products = payload.get("products", [])
    for product in products:
        product.setdefault("image_url", "")

    prices = payload.get("store_prices", [])
    payload["store_prices"] = [
        row for row in prices
        if isinstance(row.get("regular_price"), (int, float)) and row["regular_price"] > 0
    ]

    campaigns = payload.get("campaigns", [])
    clean_campaigns = []
    for camp in campaigns:
        end_date = str(camp.get("end_date", ""))
        price = camp.get("discount_price")
        if end_date >= today_str and isinstance(price, (int, float)) and price > 0:
            camp.setdefault("brochure_image_url", "")
            clean_campaigns.append(camp)
    payload["campaigns"] = clean_campaigns

    # Eski boş Türkçe anahtarlar varsa temizle
    payload.pop("mağaza_fiyatları", None)
    payload.pop("kampanyalar", None)

    meta = payload.setdefault("meta", {})
    meta["updated_at"] = today_str
    meta["timezone"] = "Europe/Istanbul"
    meta["is_demo"] = False
    meta["currency"] = "TRY"
    return payload


def main() -> None:
    raw = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    cleaned = validate_and_clean(raw)
    DATA_PATH.write_text(
        json.dumps(cleaned, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"data.json guncellendi -> {cleaned['meta']['updated_at']}")


if __name__ == "__main__":
    main()
