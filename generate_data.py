import pandas as pd
import numpy as np

np.random.seed(42)

num_rows = 10000
dates = pd.date_range(start="2020-01-01", periods=num_rows, freq="min")

close_prices = 100 + np.random.randn(num_rows).cumsum()

data = {
    "timestamp": dates,
    "open": close_prices + np.random.uniform(-1, 0, num_rows),
    "high": close_prices + np.random.uniform(0, 2, num_rows),
    "low": close_prices - np.random.uniform(0, 2, num_rows),
    "close": close_prices,
    "volume": np.random.randint(100, 10000, num_rows)
}

df = pd.DataFrame(data)
df.to_csv("data.csv", index=False)
print("data.csv created successfully with 10,000 rows!")