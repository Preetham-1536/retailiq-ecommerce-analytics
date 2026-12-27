
from pytrends.request import TrendReq
import pandas as pd
import time
from pathlib import Path

keywords = [
    "smartphone", "laptop", "headphones", "tablet", "smartwatch",
    "television", "camera", "saree", "kurti", "mens clothing",
    "womens clothing", "t shirt", "jeans", "running shoes", "sneakers",
    "sandals", "handbags", "watches", "jewellery", "makeup",
    "skincare", "furniture", "home decor", "kitchen appliances",
    "grocery", "fitness equipment", "toys", "books",
    "baby products", "car accessories"
]

output_file = Path(__file__).parent / "google_trends_2026.csv"
all_data = []

for i in range(0, len(keywords), 5):
    batch = keywords[i:i + 5]
    print("Collecting:", batch)

    try:
        pytrends = TrendReq(hl="en-IN", tz=330)

        pytrends.build_payload(
            batch,
            cat=0,
            timeframe="today 12-m",
            geo="IN"
        )

        data = pytrends.interest_over_time()

        if not data.empty:
            all_data.append(data)

        time.sleep(5)

    except Exception as e:
        print("Batch failed:", batch)
        print("Error:", e)

if all_data:
    result = pd.concat(all_data, axis=1)
    result = result.loc[:, ~result.columns.duplicated()]
    result.to_csv(output_file, index_label="date")
    print("\nGoogle Trends data updated successfully!")
    print("Saved to:", output_file)
    print(result.tail())
else:
    print("\nUpdate failed. Existing CSV was not changed.")
