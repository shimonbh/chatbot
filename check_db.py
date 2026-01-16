import sqlite3

def check_db():
    try:
        conn = sqlite3.connect('products4.db')
        cursor = conn.cursor()
        
        # Check for 27 inch 4K products
        print("Checking for 27 inch 4K products...")
        cursor.execute("SELECT id, category, brand, size_inch, resolution, price FROM products WHERE size_inch=27 AND resolution='4K'")
        rows = cursor.fetchall()
        
        if rows:
            print(f"Found {len(rows)} matching products:")
            for row in rows:
                print(row)
        else:
            print("No matching products found.")
            
        # Check what resolutions exist for 27 inch screens
        print("\nChecking resolutions for 27 inch screens:")
        cursor.execute("SELECT DISTINCT resolution FROM products WHERE size_inch=27")
        print(cursor.fetchall())
        
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_db()
