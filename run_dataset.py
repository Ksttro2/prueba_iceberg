import csv
import json
import os
import time
from pathlib import Path
from scraping import scrape_pdp

INPUT_CSV = "goofish_urls.csv"
OUTPUT_CSV = "goofish_urls_filled.csv"
SLEEP_S = 0.1

FIELDS = [
    "URL",
    "ITEM_ID","CATEGORY_ID","TITLE","IMAGES","SOLD_PRICE",
    "BROWSE_COUNT","WANT_COUNT","COLLECT_COUNT","QUANTITY","GMT_CREATE","SELLER_ID"
]

def main():
    print("=== RUN DATASET ===")
    print("Working dir:", os.getcwd())
    print("Input:", os.path.abspath(INPUT_CSV))
    print("Output:", os.path.abspath(OUTPUT_CSV))

    in_path = Path(INPUT_CSV)
    if not in_path.exists():
        raise FileNotFoundError(
            f"No encontré {INPUT_CSV} en {os.getcwd()}. "
            f"Pon el CSV en esta carpeta o usa ruta absoluta en INPUT_CSV."
        )

    with open(INPUT_CSV, "r", newline="", encoding="utf-8") as fin:
        reader = csv.DictReader(fin)

        if reader.fieldnames is None:
            raise ValueError("El CSV de entrada no tiene header.")

        missing = [c for c in FIELDS if c not in reader.fieldnames]
        if missing:
            raise ValueError(f"Tu CSV no tiene estas columnas: {missing}\nHeader actual: {reader.fieldnames}")

        with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as fout:
            writer = csv.DictWriter(fout, fieldnames=FIELDS)
            writer.writeheader()
            fout.flush()

            success = skipped = failed = total = 0

            for row in reader:
                total += 1
                url = (row.get("URL") or "").strip()

                if not url:
                    writer.writerow({k: row.get(k, "") for k in FIELDS})
                    continue

                if (row.get("ITEM_ID") or "").strip():
                    skipped += 1
                    writer.writerow({k: row.get(k, "") for k in FIELDS})
                    continue

                try:
                    result = scrape_pdp(url)

                    if isinstance(result, dict) and result.get("error"):
                        failed += 1
                        writer.writerow({k: row.get(k, "") for k in FIELDS})
                        fout.flush()
                        continue

                    row["ITEM_ID"] = str(result.get("ITEM_ID", "") or "")
                    row["CATEGORY_ID"] = str(result.get("CATEGORY_ID", "") or "")
                    row["TITLE"] = result.get("TITLE") or ""

                    images = result.get("IMAGES") or []
                    row["IMAGES"] = json.dumps(images, ensure_ascii=False) if isinstance(images, list) else str(images)

                    row["SOLD_PRICE"] = str(result.get("SOLD_PRICE", "") or "")
                    row["BROWSE_COUNT"] = str(result.get("BROWSE_COUNT", "") or "")
                    row["WANT_COUNT"] = str(result.get("WANT_COUNT", "") or "")
                    row["COLLECT_COUNT"] = str(result.get("COLLECT_COUNT", "") or "")
                    row["QUANTITY"] = str(result.get("QUANTITY", "") or "")
                    row["GMT_CREATE"] = str(result.get("GMT_CREATE", "") or "")
                    row["SELLER_ID"] = str(result.get("SELLER_ID", "") or "")

                    writer.writerow({k: row.get(k, "") for k in FIELDS})
                    fout.flush()

                    success += 1
                    if success % 10 == 0:
                        print(f"OK:{success}  skipped:{skipped}  failed:{failed}  total_read:{total}")

                    time.sleep(SLEEP_S)

                except Exception as e:
                    failed += 1
                    print("ERROR on URL:", url)
                    print("Exception:", repr(e))
                    writer.writerow({k: row.get(k, "") for k in FIELDS})
                    fout.flush()

            print("DONE.")
            print(f"success={success}, skipped={skipped}, failed={failed}, total_read={total}")
            print("Output file:", os.path.abspath(OUTPUT_CSV))

if __name__ == "__main__":
    main()
