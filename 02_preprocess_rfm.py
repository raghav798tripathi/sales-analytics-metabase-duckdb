"""Feature engineering: builds RFM features per customer and scales them."""
import duckdb
import pandas as pd
from sklearn.preprocessing import StandardScaler

con = duckdb.connect("sales.duckdb", read_only=True)

# RFM = Recency, Frequency, Monetary: a classic customer analytics method
rfm = con.execute("""
SELECT customer_id,
       DATE_DIFF('day', MAX(order_date), (SELECT MAX(order_date) FROM orders)) AS recency,
       COUNT(*)    AS frequency,
       SUM(amount) AS monetary
FROM orders
WHERE status = 'Completed'
GROUP BY customer_id
""").df()
con.close()

rfm = rfm.drop_duplicates().dropna()

# Scaling: bring all features to the same range so none dominates
features = ["recency", "frequency", "monetary"]
scaler = StandardScaler()
scaled = scaler.fit_transform(rfm[features])

scaled_df = pd.DataFrame(scaled, columns=[f + "_z" for f in features])
scaled_df.insert(0, "customer_id", rfm["customer_id"].values)

rfm.to_csv("rfm_features.csv", index=False)
scaled_df.to_csv("rfm_scaled.csv", index=False)
print(rfm.describe().round(1))
print("\nSaved: rfm_features.csv and rfm_scaled.csv")
