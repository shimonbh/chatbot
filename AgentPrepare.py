import sqlite3
import random
import json
import os
import pickle
import threading
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class AgentPrepare:
    DB_NAME = "products4.db"
    FAISS_INDEX_PATH = "faiss_product_index.bin"
    FAISS_METADATA_PATH = "faiss_product_metadata.pkl"
    
    def __init__(self):
        self.client = OpenAI(
            base_url="http://localhost:1234/v1",
            api_key="lm-studio"
        )
        self.faiss_index = None
        self.product_metadata = None
        self.embedding_model = None
        self.index_lock = threading.Lock()

    def generate_product_content(self, brand, size, resolution, price):
        for out1 in range(5):
            prompt = f"""
                    Create a creative product description (5 short lines) and 5 realistic user comments
                    for a {brand} TV.

                    Specs:
                    - Size: {size} inch
                    - Resolution: {resolution}
                    - Price: ${price}

                    Return only a valid json format in this exact format:
                    {{
                    "description": "line1\\nline2\\nline3\\nline4\\nline5",
                    "comments": ["comment1", "comment2", "comment3", "comment4", "comment5"]
                    }}
            """

            try:
                response = self.client.chat.completions.create(
                    model="llama-3.2-3b-instruct",
                    temperature=0.95,
                    messages=[{"role": "user", "content": prompt}]
                )

                raw_content = response.choices[0].message.content
                for attempt in range(3):
                    try:
                        return json.loads(raw_content)
                    except Exception as e:
                        print (f"⚠️ JSON parsing error on attempt {attempt+1}: {e}")
                        if attempt == 2:
                            continue
                        
                        fix_prompt = f"""
                            The following response was supposed to be valid JSON but failed to parse:
                            ---
                            {raw_content}
                            ---
                            The original request was:
                            ---
                            {prompt}
                            ---
                            The exception was:
                            ---
                            {str(e)}
                            ---
                            Don't repeat the same mistake again
                            ---
                            dont forget to add ',' delimiter and dont forget close the json object with }}
                            Please fix the JSON format so it can be parsed correctly. Return only the corrected JSON.
                        """
                        fix_response = self.client.chat.completions.create(
                            model="llama-3.2-3b-instruct",
                            temperature=0.2,
                            messages=[{"role": "user", "content": fix_prompt}]
                        )
                        raw_content = fix_response.choices[0].message.content
            except Exception as e:
                print(f"Error generating content: {e}")
                continue
        return None

    def build_db(self):
        conn = sqlite3.connect(self.DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            brand TEXT,
            size_inch INTEGER,
            resolution TEXT,
            price REAL NOT NULL,
            description TEXT,
            user_comments TEXT
        )
        """)

        brands = ["Samsung", "LG", "Dell", "AOC", "BenQ", "ASUS"]
        resolutions = ["2K", "4K", "144Hz", "3K"]
        sizes = [24, 27, 32]

        products = []

        for i in range(100):
            brand = random.choice(brands)
            size = random.choice(sizes)
            resolution = random.choice(resolutions)
            price = random.randint(400, 1300)

            print("Generating content for: ", i)
            ai_content = self.generate_product_content(brand, size, resolution, price)
            
            if ai_content:
                products.append((
                    "TV",
                    brand,
                    size,
                    resolution,
                    price,
                    ai_content["description"],
                    json.dumps(ai_content["comments"])
                ))

        cursor.executemany("""
        INSERT INTO products (
            category, brand, size_inch, resolution, price, description, user_comments
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, products)

        conn.commit()
        conn.close()

        print("✅ Database built successfully with AI-generated descriptions & comments.")

    def build_faiss_index(self):
        print("🔨 Building FAISS index...")
        
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        conn = sqlite3.connect(self.DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT id, category, brand, size_inch, resolution, price, description, user_comments FROM products")
        products = cursor.fetchall()
        conn.close()
        
        if not products:
            print("❌ No products found in database. Please build the database first.")
            return
        
        texts = []
        metadata = []
        
        for product in products:
            prod_id, category, brand, size_inch, resolution, price, description, user_comments = product
            
            try:
                comments = json.loads(user_comments) if user_comments else []
            except:
                comments = []
            
            combined_text = f"Description: {description}\n\nUser Comments: {' | '.join(comments)}"
            
            texts.append(combined_text)
            metadata.append({
                "id": prod_id,
                "category": category,
                "brand": brand,
                "size_inch": size_inch,
                "resolution": resolution,
                "price": price,
                "description": description,
                "comments": comments
            })
        
        print(f"🔢 Generating embeddings for {len(texts)} products...")
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
        embeddings = np.array(embeddings).astype('float32')
        
        dimension = embeddings.shape[1]
        self.faiss_index = faiss.IndexFlatL2(dimension)
        self.faiss_index.add(embeddings)
        
        faiss.write_index(self.faiss_index, self.FAISS_INDEX_PATH)
        with open(self.FAISS_METADATA_PATH, 'wb') as f:
            pickle.dump(metadata, f)
        
        self.product_metadata = metadata
        
        print(f"✅ FAISS index built successfully with {self.faiss_index.ntotal} products!")

    def load_faiss_index(self):
        if self.faiss_index is not None and self.product_metadata is not None and self.embedding_model is not None:
            return

        with self.index_lock:
            if self.faiss_index is not None:
                return

            if not os.path.exists(self.FAISS_INDEX_PATH) or not os.path.exists(self.FAISS_METADATA_PATH):
                print("⚠️ FAISS index not found. Building new index...")
                self.build_faiss_index()
                return
            
            print("📂 Loading FAISS index...")
            self.faiss_index = faiss.read_index(self.FAISS_INDEX_PATH)
            
            with open(self.FAISS_METADATA_PATH, 'rb') as f:
                self.product_metadata = pickle.load(f)
            
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            
            print(f"✅ FAISS index loaded with {self.faiss_index.ntotal} products!")
