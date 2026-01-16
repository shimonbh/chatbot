import sqlite3
import os

DB_NAME = "products4.db"
# This URL assumes your API is running on localhost:8000
IMAGE_BASE_URL = "http://localhost:8000/images/"

def add_link_column():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # 1. Add the column if it doesn't exist
    try:
        cursor.execute("ALTER TABLE products ADD COLUMN image_url TEXT")
        print("✅ Added 'image_url' column to 'products' table.")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e):
            print("ℹ️ 'image_url' column already exists. Proceeding to update values.")
        else:
            print(f"❌ Error adding column: {e}")
            return

    # 2. Update all records
    cursor.execute("SELECT id FROM products")
    rows = cursor.fetchall()
    
    print(f"🔄 Updating {len(rows)} products with image links...")
    
    count = 0
    for row in rows:
        prod_id = row[0]
        # Construct link: http://localhost:8000/images/{id}.webp
        link = f"{IMAGE_BASE_URL}{prod_id}.webp"
        
        cursor.execute("UPDATE products SET image_url = ? WHERE id = ?", (link, prod_id))
        count += 1
        
    conn.commit()
    conn.close()
    print(f"✅ Successfully updated {count} products.")

if __name__ == "__main__":
    # Check/Create local directory for images
    if not os.path.exists("televisions"):
        os.makedirs("televisions")
        print("📂 Created 'televisions' directory. Please place your .webp image files here (e.g., 1.webp, 2.webp).")
    
    add_link_column()

