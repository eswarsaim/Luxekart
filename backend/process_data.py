import pandas as pd
import json
import os
import random

# Load dataset
# CHANGED: Look in current directory as we run from d:\Projects
csv_path = "events.csv" 
output_path = "backend/products.json"

if not os.path.exists(csv_path):
    print(f"Error: {csv_path} not found.")
    exit(1)

print("Loading events.csv...")
# Read only necessary columns to save memory
df = pd.read_csv(csv_path, usecols=["product_id", "category_code", "brand", "price"])

print("Processing products...")
# Drop duplicates to get unique products
products = df.drop_duplicates(subset=["product_id"]).dropna(subset=["price"]).copy()

# Fill missing values
products["brand"] = products["brand"].fillna("Generic")
products["category_code"] = products["category_code"].fillna("electronics.general")

# Enhanced Title Generation
def generate_title(row):
    brand = str(row["brand"]).capitalize() or "Generic"
    category = str(row["category_code"]).split(".")[-1].replace("_", " ").capitalize()
    
    # Specific Logic for better names
    if "samsung" in brand.lower():
        if "smartphone" in category.lower():
            models = ["Galaxy S24 Ultra", "Galaxy Z Fold5", "Galaxy A54", "Galaxy M34", "Galaxy S23 FE"]
            return f"{brand} {random.choice(models)} 5G"
        elif "tv" in category.lower():
            return f"{brand} {random.choice(['55"', '65"', '75"'])} Neo QLED 4K Smart TV"
    
    if "apple" in brand.lower():
        if "smartphone" in category.lower():
            models = ["iPhone 15 Pro Max", "iPhone 14", "iPhone 13 mini", "iPhone SE"]
            return f"{brand} {random.choice(models)}"
        elif "headphone" in category.lower() or "audio" in category.lower():
            return f"{brand} AirPods Pro (2nd Gen)"
        elif "laptop" in category.lower() or "computer" in category.lower():
            return f"{brand} MacBook Air M2"
            
    if "xiaomi" in brand.lower() or "redmi" in brand.lower():
         models = ["Note 13 Pro", "13C", "K50i"]
         return f"{brand} Redmi {random.choice(models)}"

    # Generic realistic templates
    adjectives = ["Pro", "Ultra", "Max", "Lite", "Prime", "Elite", "Plus"]
    specs = ["5G", "4K", "Wireless", "Bluetooth 5.3", "Gaming", "Noise Cancelling"]
    
    return f"{brand} {category} {random.choice(adjectives)} {random.choice(specs)}"

def get_image(category_code):
    cat = str(category_code).lower()
    
    # Phone / Smartphone (Modern, Sleek)
    if "telephone" in cat or "smartphone" in cat:
        return random.choice([
            "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=500&q=80",
            "https://images.unsplash.com/photo-1556656793-02715d8dd660?w=500&q=80",
            "https://images.unsplash.com/photo-1598327105666-5b89351aff23?w=500&q=80",
            "https://images.unsplash.com/photo-1580910051074-3eb6948d3aa0?w=500&q=80",
            "https://images.unsplash.com/photo-1592899677977-9c10ca588bbd?w=500&q=80",
            "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=500&q=80",
            "https://images.unsplash.com/photo-1533228127731-b7756b33c8b4?w=500&q=80",
            "https://images.unsplash.com/photo-1565849904461-04a58ad377e0?w=500&q=80",
            "https://images.unsplash.com/photo-1523206489230-c012c64b2b48?w=500&q=80",
            "https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb?w=500&q=80"
        ])
    
    # Computer / Laptop (Desks, Workstations)
    elif "computer" in cat or "notebook" in cat or "laptop" in cat:
        return random.choice([
            "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=500&q=80",
            "https://images.unsplash.com/photo-1517336714731-489689fd1ca4?w=500&q=80",
            "https://images.unsplash.com/photo-1593642702749-b7d2a81673bd?w=500&q=80",
            "https://images.unsplash.com/photo-1550518465-eb99e38e6840?w=500&q=80",
            "https://images.unsplash.com/photo-1498050108023-c5249f4df085?w=500&q=80",
            "https://images.unsplash.com/photo-1525547719571-a2d4ac8945e2?w=500&q=80",
            "https://images.unsplash.com/photo-1588872657578-838c641c412e?w=500&q=80",
            "https://images.unsplash.com/photo-1611186871348-b1ce696e52c9?w=500&q=80",
            "https://images.unsplash.com/photo-1541807084-5c52b6b3adef?w=500&q=80",
            "https://images.unsplash.com/photo-1531297461136-82lw8fca33f3?w=500&q=80"
        ])
    
    # TV / Monitor / Screen
    elif "tv" in cat or "monitor" in cat or "video" in cat:
        return random.choice([
            "https://images.unsplash.com/photo-1593359677879-a4bb92f829d1?w=500&q=80",
            "https://images.unsplash.com/photo-1522869635100-8946e1189311?w=500&q=80",
            "https://images.unsplash.com/photo-1511395893452-95f0376d5402?w=500&q=80",
            "https://images.unsplash.com/photo-1577979749830-f1d742b96791?w=500&q=80",
            "https://images.unsplash.com/photo-1552975084-6e027cd345c2?w=500&q=80",
            "https://images.unsplash.com/photo-1593784991095-a20506948430?w=500&q=80",
            "https://images.unsplash.com/photo-1515940175183-6798529cb860?w=500&q=80"
        ])
    
    # Audio / Headphone / Speakers
    elif "audio" in cat or "headphone" in cat or "player" in cat:
        return random.choice([
            "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500&q=80",
            "https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=500&q=80",
            "https://images.unsplash.com/photo-1583394838336-acd977736f90?w=500&q=80",
            "https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=500&q=80",
            "https://images.unsplash.com/photo-1484704849700-f032a568e944?w=500&q=80",
            "https://images.unsplash.com/photo-1612444530582-fc661f24d319?w=500&q=80",
            "https://images.unsplash.com/photo-1524678606372-987b7809707d?w=500&q=80",
            "https://images.unsplash.com/photo-1572536147248-ac59a8abfa4b?w=500&q=80"
        ])
    
    # Camera / Photography
    elif "camera" in cat or "photo" in cat:
        return random.choice([
            "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=500&q=80",
            "https://images.unsplash.com/photo-1502920917128-1aa50cbcf28b?w=500&q=80",
            "https://images.unsplash.com/photo-1519638831568-d9897f54ed69?w=500&q=80",
            "https://images.unsplash.com/photo-1564466012464-a3b84dd2f704?w=500&q=80",
            "https://images.unsplash.com/photo-1526170375885-4d8ecf77b99f?w=500&q=80"
        ])
    
    # Appliance / Kitchen / Home
    elif "appliance" in cat or "kitchen" in cat or "cleaner" in cat:
        return random.choice([
            "https://images.unsplash.com/photo-1556911220-e15b29be8c8f?w=500&q=80",
            "https://images.unsplash.com/photo-1583394838336-acd977736f90?w=500&q=80",
            "https://images.unsplash.com/photo-1574269909862-7e1d70bb8078?w=500&q=80",
            "https://images.unsplash.com/photo-1584622650111-993a426fbf0a?w=500&q=80",
            "https://images.unsplash.com/photo-1580820786963-89bd7c45fb0a?w=500&q=80"
        ])
    
    # Watch / Wearable
    elif "watch" in cat or "clock" in cat:
        return random.choice([
            "https://images.unsplash.com/photo-1508685096489-7aacd43bd3b1?w=500&q=80",
            "https://images.unsplash.com/photo-1523170335258-f5ed11844a49?w=500&q=80",
            "https://images.unsplash.com/photo-1524592094714-0f0654e20314?w=500&q=80",
            "https://images.unsplash.com/photo-1434056886845-dac89dd99199?w=500&q=80",
            "https://images.unsplash.com/photo-1542496658-e33a6d0d50f6?w=500&q=80",
            "https://images.unsplash.com/photo-1517502474097-f9b30659dadb?w=500&q=80"
        ])
        
    else:
        # Default Gadgets (Abstract Tech & Accessories)
        return random.choice([
            "https://images.unsplash.com/photo-1526738549149-8e07eca6c147?w=500&q=80",
            "https://images.unsplash.com/photo-1542435503-956c469947f6?w=500&q=80",
            "https://images.unsplash.com/photo-1518770660439-4636190af475?w=500&q=80",
            "https://images.unsplash.com/photo-1468495244123-6c6c73366362?w=500&q=80",
            "https://images.unsplash.com/photo-1535223289827-42f1e9919769?w=500&q=80",
            "https://images.unsplash.com/photo-1550009158-9ebf69173e03?w=500&q=80",
            "https://images.unsplash.com/photo-1629131726692-1accd0c53ce0?w=500&q=80"
        ])

# Apply transformations
products["title"] = products.apply(generate_title, axis=1)
products["price_inr"] = (products["price"] * 85).astype(int) # Convert to INR
products["image"] = products["category_code"].apply(get_image)

# Select final columns
final_products = products[["product_id", "brand", "category_code", "price", "price_inr", "title", "image"]]

# Convert to list of dicts
products_list = final_products.to_dict(orient="records")

# Save to JSON
with open(output_path, "w") as f:
    json.dump(products_list, f, indent=2)

print(f"Saved {len(products_list)} products to {output_path}")
