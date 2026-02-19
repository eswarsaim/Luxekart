import pandas as pd
import pickle
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import MinMaxScaler
import os

# Paths
csv_path = "events.csv"
model_path = "backend/model.pkl"

if not os.path.exists(csv_path):
    print(f"Error: {csv_path} not found.")
    exit(1)

print("Loading events for model training...")
# Load data
df = pd.read_csv(csv_path, usecols=["user_id", "product_id", "event_type", "price"])

# Filter for faster training (optional, user has small dataset requirement but file is large)
# We will use top 10000 users/products to speed up
top_users = df["user_id"].value_counts().head(5000).index
df = df[df["user_id"].isin(top_users)]

print("Feature Engineering...")
# 1. Interaction Score
event_weights = {"view": 1, "cart": 5, "purchase": 10}
df["score"] = df["event_type"].map(event_weights)

# User-Product Feature: Total Score
user_product_features = df.groupby(["user_id", "product_id"])["score"].sum().reset_index()

# Product Feature: Popularity and Price
product_features = df.groupby("product_id").agg(
    popularity=("user_id", "count"),
    avg_price=("price", "mean")
).reset_index()

# Merge
data = user_product_features.merge(product_features, on="product_id")

# Target Data (Binary Classification: Purchased or Not)
# For this simplified model, we'll treat high interaction score as "interested" (1) and low as "not interested" (0)
# In a real scenario, we'd use future purchase as target, but we'll adapt user's notebook logic
threshold = 5 # arbitrary threshold for "interest"
data["target"] = (data["score"] >= threshold).astype(int)

# Features
X = data[["score", "popularity", "avg_price"]].fillna(0)
y = data["target"]

# Scale
scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)

print("Training Random Forest...")
model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
model.fit(X_scaled, y)

# Save
with open(model_path, "wb") as f:
    pickle.dump({"model": model, "scaler": scaler}, f)

print(f"Model saved to {model_path}")
