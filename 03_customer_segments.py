"""ML: KMeans customer segmentation on scaled RFM features."""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

rfm = pd.read_csv("rfm_features.csv")
scaled = pd.read_csv("rfm_scaled.csv")
X = scaled[["recency_z", "frequency_z", "monetary_z"]]

# Try 2 to 6 clusters and pick the best by silhouette score
scores = {}
for k in range(2, 7):
    labels = KMeans(n_clusters=k, n_init=10, random_state=42).fit_predict(X)
    scores[k] = silhouette_score(X, labels)
    print("k =", k, "silhouette =", round(scores[k], 3))

best_k = max(scores, key=scores.get)
print("\nBest number of clusters:", best_k)

rfm["segment"] = KMeans(n_clusters=best_k, n_init=10, random_state=42).fit_predict(X)

# Understand each segment
print(rfm.groupby("segment")[["recency", "frequency", "monetary"]].mean().round(1))
print(rfm["segment"].value_counts())

plt.figure(figsize=(6, 4))
plt.scatter(rfm["frequency"], rfm["monetary"], c=rfm["segment"], cmap="viridis")
plt.xlabel("Frequency")
plt.ylabel("Monetary")
plt.title("Customer segments")
plt.tight_layout()
plt.savefig("customer_segments.png")

rfm.to_csv("customer_segments.csv", index=False)
print("\nSaved: customer_segments.csv and customer_segments.png")
