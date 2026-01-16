"""
Agent Tools for Multi-Agent System
Provides specialized tools for catalog search, inventory management, and branch information
"""

import os
import json
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import logging

# Mock data for demonstration - in production, these would connect to real databases/APIs
@dataclass
class Product:
    id: str
    name: str
    description: str
    price: float
    category: str
    brand: str
    specifications: Dict[str, Any]
    image_url: Optional[str] = None
    tags: List[str] = None

@dataclass
class InventoryItem:
    product_id: str
    warehouse_location: str
    stock_level: int
    reserved_stock: int
    available_stock: int
    last_updated: datetime
    restock_date: Optional[datetime] = None

@dataclass
class Branch:
    id: str
    name: str
    address: str
    city: str
    phone: str
    email: str
    hours: Dict[str, str]
    services: List[str]
    coordinates: Dict[str, float]

class CatalogSearchTool:
    """RAG-powered catalog search tool"""
    
    def __init__(self):
        self.products = self._initialize_mock_products()
        self.logger = logging.getLogger(__name__)
    
    def _initialize_mock_products(self) -> List[Product]:
        """Initialize mock product catalog"""
        return [
            Product(
                id="LAPTOP001",
                name="Professional Laptop Pro 15",
                description="High-performance laptop with 16GB RAM, 512GB SSD, Intel i7 processor",
                price=1299.99,
                category="Electronics",
                brand="TechBrand",
                specifications={
                    "processor": "Intel Core i7-12700H",
                    "ram": "16GB DDR4",
                    "storage": "512GB NVMe SSD",
                    "display": "15.6\" Full HD IPS",
                    "graphics": "Intel Iris Xe",
                    "battery": "8 hours",
                    "weight": "1.8kg"
                },
                image_url="https://via.placeholder.com/400x300/4F46E5/FFFFFF?text=Laptop",
                tags=["laptop", "computer", "professional", "work", "portable"]
            ),
            Product(
                id="PHONE001",
                name="SmartPhone X Pro",
                description="Latest smartphone with advanced camera system and 5G connectivity",
                price=899.99,
                category="Electronics",
                brand="PhoneBrand",
                specifications={
                    "display": "6.7\" OLED",
                    "camera": "108MP Triple Camera",
                    "storage": "256GB",
                    "ram": "12GB",
                    "battery": "5000mAh",
                    "connectivity": "5G, WiFi 6",
                    "os": "Android 13"
                },
                image_url="https://via.placeholder.com/400x300/10B981/FFFFFF?text=Phone",
                tags=["smartphone", "mobile", "camera", "5g", "android"]
            ),
            Product(
                id="TABLET001",
                name="Creative Tablet Pro",
                description="Professional tablet for digital artists and designers",
                price=649.99,
                category="Electronics",
                brand="ArtBrand",
                specifications={
                    "display": "12.9\" Retina",
                    "processor": "A15 Bionic",
                    "storage": "128GB",
                    "stylus": "Included",
                    "battery": "10 hours",
                    "weight": "682g"
                },
                image_url="https://via.placeholder.com/400x300/F59E0B/FFFFFF?text=Tablet",
                tags=["tablet", "drawing", "creative", "design", "stylus"]
            ),
            Product(
                id="HEADPHONES001",
                name="Wireless Noise-Canceling Headphones",
                description="Premium wireless headphones with active noise cancellation",
                price=299.99,
                category="Audio",
                brand="AudioBrand",
                specifications={
                    "type": "Over-ear",
                    "connectivity": "Bluetooth 5.2",
                    "battery": "30 hours",
                    "noise_cancellation": "Active ANC",
                    "drivers": "40mm",
                    "weight": "250g"
                },
                image_url="https://via.placeholder.com/400x300/8B5CF6/FFFFFF?text=Headphones",
                tags=["headphones", "wireless", "noise-canceling", "audio", "music"]
            )
        ]
    
    async def search_products(self, query: str, category: Optional[str] = None, 
                            max_results: int = 5) -> List[Dict[str, Any]]:
        """Search products using RAG-like similarity matching"""
        try:
            query_lower = query.lower()
            results = []
            
            for product in self.products:
                score = 0
                
                # Search in name
                if any(word in product.name.lower() for word in query_lower.split()):
                    score += 3
                
                # Search in description
                if any(word in product.description.lower() for word in query_lower.split()):
                    score += 2
                
                # Search in tags
                if product.tags and any(tag in query_lower for tag in product.tags):
                    score += 2
                
                # Search in category
                if product.category.lower() in query_lower:
                    score += 1
                
                # Search in brand
                if product.brand.lower() in query_lower:
                    score += 1
                
                # Category filter
                if category and product.category.lower() != category.lower():
                    continue
                
                if score > 0:
                    results.append({
                        "product": product,
                        "score": score
                    })
            
            # Sort by relevance score
            results.sort(key=lambda x: x["score"], reverse=True)
            
            # Format results
            formatted_results = []
            for result in results[:max_results]:
                product = result["product"]
                formatted_results.append({
                    "id": product.id,
                    "name": product.name,
                    "description": product.description,
                    "price": product.price,
                    "category": product.category,
                    "brand": product.brand,
                    "specifications": product.specifications,
                    "image_url": product.image_url,
                    "relevance_score": result["score"]
                })
            
            return formatted_results
            
        except Exception as e:
            self.logger.error(f"Error searching products: {e}")
            return []
    
    async def get_product_details(self, product_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific product"""
        try:
            for product in self.products:
                if product.id == product_id:
                    return {
                        "id": product.id,
                        "name": product.name,
                        "description": product.description,
                        "price": product.price,
                        "category": product.category,
                        "brand": product.brand,
                        "specifications": product.specifications,
                        "image_url": product.image_url,
                        "tags": product.tags
                    }
            return None
        except Exception as e:
            self.logger.error(f"Error getting product details: {e}")
            return None

class InventorySearchTool:
    """Tool for checking inventory levels and availability"""
    
    def __init__(self):
        self.inventory = self._initialize_mock_inventory()
        self.logger = logging.getLogger(__name__)
    
    def _initialize_mock_inventory(self) -> List[InventoryItem]:
        """Initialize mock inventory data"""
        return [
            InventoryItem(
                product_id="LAPTOP001",
                warehouse_location="Main Warehouse",
                stock_level=25,
                reserved_stock=5,
                available_stock=20,
                last_updated=datetime.now(),
                restock_date=datetime.now() + timedelta(days=7)
            ),
            InventoryItem(
                product_id="PHONE001",
                warehouse_location="Main Warehouse",
                stock_level=50,
                reserved_stock=10,
                available_stock=40,
                last_updated=datetime.now()
            ),
            InventoryItem(
                product_id="TABLET001",
                warehouse_location="Secondary Warehouse",
                stock_level=15,
                reserved_stock=3,
                available_stock=12,
                last_updated=datetime.now()
            ),
            InventoryItem(
                product_id="HEADPHONES001",
                warehouse_location="Main Warehouse",
                stock_level=0,
                reserved_stock=0,
                available_stock=0,
                last_updated=datetime.now(),
                restock_date=datetime.now() + timedelta(days=14)
            )
        ]
    
    async def check_availability(self, product_id: str) -> Dict[str, Any]:
        """Check product availability across all warehouses"""
        try:
            inventory_items = [item for item in self.inventory if item.product_id == product_id]
            
            if not inventory_items:
                return {
                    "product_id": product_id,
                    "available": False,
                    "total_stock": 0,
                    "locations": [],
                    "message": "Product not found in inventory"
                }
            
            total_available = sum(item.available_stock for item in inventory_items)
            locations = []
            
            for item in inventory_items:
                locations.append({
                    "warehouse": item.warehouse_location,
                    "available_stock": item.available_stock,
                    "total_stock": item.stock_level,
                    "reserved_stock": item.reserved_stock,
                    "last_updated": item.last_updated.isoformat(),
                    "restock_date": item.restock_date.isoformat() if item.restock_date else None
                })
            
            return {
                "product_id": product_id,
                "available": total_available > 0,
                "total_available_stock": total_available,
                "locations": locations,
                "estimated_delivery": self._calculate_delivery_time(inventory_items[0])
            }
            
        except Exception as e:
            self.logger.error(f"Error checking availability: {e}")
            return {"error": str(e)}
    
    def _calculate_delivery_time(self, inventory_item: InventoryItem) -> str:
        """Calculate estimated delivery time based on stock and location"""
        if inventory_item.available_stock > 0:
            if inventory_item.warehouse_location == "Main Warehouse":
                return "1-2 business days"
            else:
                return "3-5 business days"
        elif inventory_item.restock_date:
            days_until_restock = (inventory_item.restock_date - datetime.now()).days
            return f"Available in {days_until_restock} days, then 1-2 business days delivery"
        else:
            return "Currently unavailable"

class BranchSearchTool:
    """Tool for finding branch information"""
    
    def __init__(self):
        self.branches = self._initialize_mock_branches()
        self.logger = logging.getLogger(__name__)
    
    def _initialize_mock_branches(self) -> List[Branch]:
        """Initialize mock branch data"""
        return [
            Branch(
                id="BRANCH001",
                name="Downtown Branch",
                address="123 Main Street, Downtown",
                city="Tel Aviv",
                phone="+972-3-1234567",
                email="downtown@company.com",
                hours={
                    "sunday": "9:00-18:00",
                    "monday": "9:00-18:00",
                    "tuesday": "9:00-18:00",
                    "wednesday": "9:00-18:00",
                    "thursday": "9:00-18:00",
                    "friday": "9:00-14:00",
                    "saturday": "Closed"
                },
                services=["Sales", "Customer Support", "Technical Service", "Returns"],
                coordinates={"lat": 32.0853, "lng": 34.7818}
            ),
            Branch(
                id="BRANCH002",
                name="North Branch",
                address="456 North Avenue, Haifa",
                city="Haifa",
                phone="+972-4-7654321",
                email="north@company.com",
                hours={
                    "sunday": "10:00-19:00",
                    "monday": "10:00-19:00",
                    "tuesday": "10:00-19:00",
                    "wednesday": "10:00-19:00",
                    "thursday": "10:00-19:00",
                    "friday": "10:00-15:00",
                    "saturday": "Closed"
                },
                services=["Sales", "Customer Support", "Returns"],
                coordinates={"lat": 32.7940, "lng": 34.9896}
            ),
            Branch(
                id="BRANCH003",
                name="South Branch",
                address="789 Desert Road, Beer Sheva",
                city="Beer Sheva",
                phone="+972-8-9876543",
                email="south@company.com",
                hours={
                    "sunday": "8:00-17:00",
                    "monday": "8:00-17:00",
                    "tuesday": "8:00-17:00",
                    "wednesday": "8:00-17:00",
                    "thursday": "8:00-17:00",
                    "friday": "8:00-13:00",
                    "saturday": "Closed"
                },
                services=["Sales", "Technical Service"],
                coordinates={"lat": 31.2518, "lng": 34.7915}
            )
        ]
    
    async def find_branches(self, city: Optional[str] = None, 
                          service: Optional[str] = None) -> List[Dict[str, Any]]:
        """Find branches by city or service"""
        try:
            results = []
            
            for branch in self.branches:
                # Filter by city if specified
                if city and city.lower() not in branch.city.lower():
                    continue
                
                # Filter by service if specified
                if service and not any(service.lower() in s.lower() for s in branch.services):
                    continue
                
                results.append({
                    "id": branch.id,
                    "name": branch.name,
                    "address": branch.address,
                    "city": branch.city,
                    "phone": branch.phone,
                    "email": branch.email,
                    "hours": branch.hours,
                    "services": branch.services,
                    "coordinates": branch.coordinates
                })
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error finding branches: {e}")
            return []
    
    async def get_branch_details(self, branch_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific branch"""
        try:
            for branch in self.branches:
                if branch.id == branch_id:
                    return {
                        "id": branch.id,
                        "name": branch.name,
                        "address": branch.address,
                        "city": branch.city,
                        "phone": branch.phone,
                        "email": branch.email,
                        "hours": branch.hours,
                        "services": branch.services,
                        "coordinates": branch.coordinates,
                        "current_status": self._get_current_status(branch)
                    }
            return None
        except Exception as e:
            self.logger.error(f"Error getting branch details: {e}")
            return None
    
    def _get_current_status(self, branch: Branch) -> str:
        """Determine if branch is currently open"""
        now = datetime.now()
        day_name = now.strftime("%A").lower()
        current_time = now.strftime("%H:%M")
        
        if day_name in branch.hours:
            hours = branch.hours[day_name]
            if hours == "Closed":
                return "Closed"
            
            try:
                open_time, close_time = hours.split("-")
                if open_time <= current_time <= close_time:
                    return "Open"
                else:
                    return f"Closed (Opens at {open_time})"
            except:
                return "Unknown"
        
        return "Unknown"

# Tool instances
catalog_tool = CatalogSearchTool()
inventory_tool = InventorySearchTool()
branch_tool = BranchSearchTool()
