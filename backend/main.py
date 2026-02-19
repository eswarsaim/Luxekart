from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import json
import random
import pickle
import pandas as pd
import numpy as np
import os

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load Data and Model
products = []
model_data = None

def load_data():
    global products, model_data
    if os.path.exists("backend/products.json"):
        with open("backend/products.json", "r") as f:
            products = json.load(f)
    else:
        print("Warning: products.json not found")

    if os.path.exists("backend/model.pkl"):
        with open("backend/model.pkl", "rb") as f:
            model_data = pickle.load(f)
    else:
        print("Warning: model.pkl not found")

load_data()

@app.on_event("startup")
async def startup_event():
    load_data()
    print(f"Loaded {len(products)} products on startup.")

# Data Reload Triggered - Fix Product Loading
# Data Models
class Event(BaseModel):
    user_id: str
    product_id: int
    event_type: str # view, cart, purchase
    
class RecommendationRequest(BaseModel):
    history: list[int] = []
    search_query: str = None

# Helper to find product
def find_product(pid):
    return next((p for p in products if p["product_id"] == pid), None)


@app.get("/products")
def get_products(page: int = 1, limit: int = 20, q: str = None):
    # Filter by query if provided
    filtered_products = products
    if q:
        q_lower = q.lower()
        filtered_products = [
            p for p in products 
            if q_lower in p["title"].lower() 
            or q_lower in p["brand"].lower()
            or q_lower in p.get("category_code", "").lower()
        ]

    start = (page - 1) * limit
    end = start + limit
    
    return {
        "total": len(filtered_products),
        "page": page,
        "products": filtered_products[start:end]
    }

@app.get("/products/{product_id}")
def get_product_detail(product_id: int):
    product = find_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Mock similar products (same category)
    similar = [
        p for p in products 
        if p["category_code"] == product["category_code"] and p["product_id"] != product_id
    ]
    return {
        **product,
        "similar_products": random.sample(similar, min(4, len(similar)))
    }

@app.post("/recommend/{user_id}")
def recommend(user_id: str, request: RecommendationRequest = RecommendationRequest()):
    MAX_RECS = 15
    seen_ids = set(request.history or [])
    final_recs = []

    def add_unique(items, limit):
        added = 0
        for p in items:
            if p["product_id"] not in seen_ids and added < limit:
                final_recs.append(p)
                seen_ids.add(p["product_id"])
                added += 1

    # 1. Search-based recommendations
    if request.search_query:
        q_lower = request.search_query.lower()
        search_recs = [
            p for p in products
            if q_lower in p["title"].lower() or q_lower in p["brand"].lower()
        ]
        random.shuffle(search_recs)
        add_unique(search_recs, 4)

    # 2. History-based recommendations (categories + brands)
    if request.history:
        viewed_products = [p for p in products if p["product_id"] in request.history]
        if viewed_products:
            # Collect all categories and brands from history
            categories = [p.get("category_code", "") for p in viewed_products if p.get("category_code")]
            brands = [p.get("brand", "") for p in viewed_products if p.get("brand")]

            # Rank categories by frequency
            unique_cats = list(set(categories))
            unique_cats.sort(key=lambda c: categories.count(c), reverse=True)

            # Category-based recs (up to 6 from top categories)
            cat_recs = []
            for cat in unique_cats[:3]:
                cat_recs.extend([
                    p for p in products
                    if p.get("category_code") == cat and p["product_id"] not in seen_ids
                ])
            random.shuffle(cat_recs)
            add_unique(cat_recs, 6)

            # Brand-based recs (up to 3)
            unique_brands = list(set(brands))
            brand_recs = []
            for brand in unique_brands[:3]:
                brand_recs.extend([
                    p for p in products
                    if p.get("brand", "").lower() == brand.lower() and p["product_id"] not in seen_ids
                ])
            random.shuffle(brand_recs)
            add_unique(brand_recs, 3)

    # 3. Fill remaining with popular / random products
    remaining_needed = MAX_RECS - len(final_recs)
    if remaining_needed > 0:
        candidates = [p for p in products if p["product_id"] not in seen_ids]
        if candidates:
            random.shuffle(candidates)
            add_unique(candidates, remaining_needed)

    return final_recs

@app.post("/event")
def log_event(event: Event):
    # Format: 2020-09-24 11:57:06 UTC,view,1996170,...
    print(f"Logged event: {event.event_type} for user {event.user_id} on product {event.product_id}")
    # In a real system, this would append to a DB or Kafka stream
    return {"status": "success"}

app.mount("/", StaticFiles(directory="backend/static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
