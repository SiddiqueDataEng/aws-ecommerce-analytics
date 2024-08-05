#!/usr/bin/env python3
"""
E-Commerce Data Generator
Generates realistic sample data for AWS data engineering and analytics project.
"""

import csv
import json
import random
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any

import pandas as pd
from faker import Faker

# Initialize Faker
fake = Faker()
Faker.seed(42)
random.seed(42)

class ECommerceDataGenerator:
    """Generates realistic e-commerce data for analytics."""
    
    def __init__(self, output_dir: str = "data/raw"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Product categories and their characteristics
        self.categories = {
            "Electronics": {
                "price_range": (50, 2000),
                "weight_range": (0.1, 5.0),
                "brands": ["Apple", "Samsung", "Sony", "LG", "Dell", "HP", "Lenovo"]
            },
            "Clothing": {
                "price_range": (10, 500),
                "weight_range": (0.1, 2.0),
                "brands": ["Nike", "Adidas", "Zara", "H&M", "Uniqlo", "Gap"]
            },
            "Home & Garden": {
                "price_range": (20, 1000),
                "weight_range": (0.5, 20.0),
                "brands": ["IKEA", "Home Depot", "Lowe's", "Wayfair", "Target"]
            },
            "Books": {
                "price_range": (5, 100),
                "weight_range": (0.1, 1.0),
                "brands": ["Penguin", "Random House", "HarperCollins", "Simon & Schuster"]
            },
            "Sports": {
                "price_range": (15, 800),
                "weight_range": (0.2, 10.0),
                "brands": ["Nike", "Adidas", "Under Armour", "Puma", "Reebok"]
            }
        }
        
        # Customer segments
        self.customer_segments = ["Premium", "Regular", "Budget", "VIP"]
        
        # Payment methods
        self.payment_methods = ["Credit Card", "Debit Card", "PayPal", "Apple Pay", "Google Pay"]
        
        # Shipping methods
        self.shipping_methods = ["Standard", "Express", "Overnight", "Free Shipping"]
        
    def generate_products(self, num_products: int = 1000) -> pd.DataFrame:
        """Generate product catalog data."""
        products = []
        
        for i in range(num_products):
            category = random.choice(list(self.categories.keys()))
            category_info = self.categories[category]
            
            price = round(random.uniform(*category_info["price_range"]), 2)
            cost = round(random.uniform(category_info["price_range"][0] * 0.3, price * 0.8), 2)
            
            product = {
                "product_id": str(uuid.uuid4()),
                "product_name": fake.word().title() + " " + fake.word().title(),
                "category": category,
                "brand": random.choice(category_info["brands"]),
                "price": price,
                "cost": cost,
                "weight_kg": round(random.uniform(*category_info["weight_range"]), 2),
                "sku": fake.ean13(),
                "description": fake.text(max_nb_chars=200),
                "is_active": random.choice([True, True, True, False]),  # 75% active
                "created_date": fake.date_between(start_date="-2y", end_date="today"),
                "last_updated": fake.date_between(start_date="-6m", end_date="today")
            }
            products.append(product)
        
        df = pd.DataFrame(products)
        df.to_csv(self.output_dir / "products.csv", index=False)
        print(f"Generated {len(products)} products")
        return df
    
    def generate_customers(self, num_customers: int = 5000) -> pd.DataFrame:
        """Generate customer data."""
        customers = []
        
        for i in range(num_customers):
            customer = {
                "customer_id": str(uuid.uuid4()),
                "first_name": fake.first_name(),
                "last_name": fake.last_name(),
                "email": fake.email(),
                "phone": fake.phone_number(),
                "address": fake.address(),
                "city": fake.city(),
                "state": fake.state(),
                "zip_code": fake.zipcode(),
                "country": fake.country(),
                "customer_segment": random.choice(self.customer_segments),
                "registration_date": fake.date_between(start_date="-3y", end_date="today"),
                "total_orders": 0,  # Will be updated after order generation
                "total_spent": 0.0,  # Will be updated after order generation
                "is_active": random.choice([True, True, True, False])
            }
            customers.append(customer)
        
        df = pd.DataFrame(customers)
        df.to_csv(self.output_dir / "customers.csv", index=False)
        print(f"Generated {len(customers)} customers")
        return df
    
    def generate_orders(self, customers_df: pd.DataFrame, products_df: pd.DataFrame, 
                       num_orders: int = 10000) -> pd.DataFrame:
        """Generate order and order items data."""
        orders = []
        order_items = []
        
        # Get active customers and products
        active_customers = customers_df[customers_df['is_active'] == True]
        active_products = products_df[products_df['is_active'] == True]
        
        for i in range(num_orders):
            customer = active_customers.sample(n=1).iloc[0]
            order_date = fake.date_between(start_date="-1y", end_date="today")
            
            order = {
                "order_id": str(uuid.uuid4()),
                "customer_id": customer["customer_id"],
                "order_date": order_date,
                "order_status": random.choice(["Completed", "Completed", "Completed", "Shipped", "Processing", "Cancelled"]),
                "payment_method": random.choice(self.payment_methods),
                "shipping_method": random.choice(self.shipping_methods),
                "shipping_address": customer["address"],
                "shipping_city": customer["city"],
                "shipping_state": customer["state"],
                "shipping_zip": customer["zip_code"],
                "shipping_country": customer["country"],
                "subtotal": 0.0,
                "tax_amount": 0.0,
                "shipping_cost": 0.0,
                "discount_amount": 0.0,
                "total_amount": 0.0
            }
            
            # Generate 1-5 items per order
            num_items = random.randint(1, 5)
            order_subtotal = 0.0
            
            for j in range(num_items):
                product = active_products.sample(n=1).iloc[0]
                quantity = random.randint(1, 5)
                unit_price = product["price"]
                line_total = quantity * unit_price
                order_subtotal += line_total
                
                item = {
                    "order_item_id": str(uuid.uuid4()),
                    "order_id": order["order_id"],
                    "product_id": product["product_id"],
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "line_total": line_total,
                    "discount_percent": random.choice([0, 0, 0, 5, 10, 15])  # 50% chance of discount
                }
                order_items.append(item)
            
            # Calculate order totals
            tax_rate = random.uniform(0.05, 0.12)  # 5-12% tax
            shipping_cost = random.uniform(0, 15) if order["shipping_method"] != "Free Shipping" else 0
            discount_percent = random.choice([0, 0, 0, 5, 10])  # 25% chance of order discount
            
            order["subtotal"] = round(order_subtotal, 2)
            order["tax_amount"] = round(order_subtotal * tax_rate, 2)
            order["shipping_cost"] = round(shipping_cost, 2)
            order["discount_amount"] = round(order_subtotal * (discount_percent / 100), 2)
            order["total_amount"] = round(order["subtotal"] + order["tax_amount"] + 
                                        order["shipping_cost"] - order["discount_amount"], 2)
            
            orders.append(order)
        
        # Save orders and order items
        orders_df = pd.DataFrame(orders)
        orders_df.to_csv(self.output_dir / "orders.csv", index=False)
        
        order_items_df = pd.DataFrame(order_items)
        order_items_df.to_csv(self.output_dir / "order_items.csv", index=False)
        
        print(f"Generated {len(orders)} orders with {len(order_items)} order items")
        return orders_df, order_items_df
    
    def generate_inventory(self, products_df: pd.DataFrame) -> pd.DataFrame:
        """Generate inventory data."""
        inventory = []
        
        for _, product in products_df.iterrows():
            # Generate inventory records for the last 6 months
            start_date = datetime.now() - timedelta(days=180)
            
            for i in range(180):  # Daily records for 6 months
                date = start_date + timedelta(days=i)
                
                # Simulate realistic inventory patterns
                base_stock = random.randint(10, 1000)
                seasonal_factor = 1 + 0.3 * abs(date.month - 6) / 6  # Higher in summer
                stock_level = int(base_stock * seasonal_factor)
                
                # Add some randomness
                stock_level += random.randint(-50, 50)
                stock_level = max(0, stock_level)
                
                inventory_record = {
                    "inventory_id": str(uuid.uuid4()),
                    "product_id": product["product_id"],
                    "date": date.date(),
                    "stock_level": stock_level,
                    "reorder_point": random.randint(20, 100),
                    "supplier_lead_time_days": random.randint(1, 14),
                    "cost_per_unit": product["cost"]
                }
                inventory.append(inventory_record)
        
        df = pd.DataFrame(inventory)
        df.to_csv(self.output_dir / "inventory.csv", index=False)
        print(f"Generated {len(inventory)} inventory records")
        return df
    
    def generate_website_events(self, customers_df: pd.DataFrame, products_df: pd.DataFrame,
                               num_events: int = 50000) -> pd.DataFrame:
        """Generate website analytics events."""
        events = []
        
        event_types = ["page_view", "product_view", "add_to_cart", "purchase", "search"]
        
        for i in range(num_events):
            customer = customers_df.sample(n=1).iloc[0]
            product = products_df.sample(n=1).iloc[0]
            event_date = fake.date_time_between(start_date="-6m", end_date="now")
            
            event = {
                "event_id": str(uuid.uuid4()),
                "customer_id": customer["customer_id"],
                "product_id": product["product_id"],
                "event_type": random.choice(event_types),
                "event_timestamp": event_date,
                "session_id": str(uuid.uuid4()),
                "page_url": fake.url(),
                "user_agent": fake.user_agent(),
                "ip_address": fake.ipv4(),
                "referrer": fake.url() if random.random() > 0.3 else "",
                "search_query": fake.word() if random.random() > 0.7 else "",
                "device_type": random.choice(["Desktop", "Mobile", "Tablet"]),
                "browser": random.choice(["Chrome", "Safari", "Firefox", "Edge"]),
                "operating_system": random.choice(["Windows", "macOS", "iOS", "Android", "Linux"])
            }
            events.append(event)
        
        df = pd.DataFrame(events)
        df.to_csv(self.output_dir / "website_events.csv", index=False)
        print(f"Generated {len(events)} website events")
        return df
    
    def generate_supplier_data(self, num_suppliers: int = 50) -> pd.DataFrame:
        """Generate supplier data."""
        suppliers = []
        
        for i in range(num_suppliers):
            supplier = {
                "supplier_id": str(uuid.uuid4()),
                "supplier_name": fake.company(),
                "contact_name": fake.name(),
                "email": fake.email(),
                "phone": fake.phone_number(),
                "address": fake.address(),
                "city": fake.city(),
                "state": fake.state(),
                "zip_code": fake.zipcode(),
                "country": fake.country(),
                "payment_terms": random.choice(["Net 30", "Net 60", "Net 90"]),
                "credit_limit": random.randint(10000, 1000000),
                "is_active": random.choice([True, True, True, False]),
                "created_date": fake.date_between(start_date="-5y", end_date="today")
            }
            suppliers.append(supplier)
        
        df = pd.DataFrame(suppliers)
        df.to_csv(self.output_dir / "suppliers.csv", index=False)
        print(f"Generated {num_suppliers} suppliers")
        return df
    
    def generate_all_data(self):
        """Generate all sample data files."""
        print("🚀 Starting E-Commerce Data Generation...")
        
        # Generate base data
        products_df = self.generate_products(1000)
        customers_df = self.generate_customers(5000)
        suppliers_df = self.generate_supplier_data(50)
        
        # Generate dependent data
        orders_df, order_items_df = self.generate_orders(customers_df, products_df, 10000)
        inventory_df = self.generate_inventory(products_df)
        events_df = self.generate_website_events(customers_df, products_df, 50000)
        
        # Create data summary
        summary = {
            "generation_date": datetime.now().isoformat(),
            "total_products": len(products_df),
            "total_customers": len(customers_df),
            "total_orders": len(orders_df),
            "total_order_items": len(order_items_df),
            "total_inventory_records": len(inventory_df),
            "total_website_events": len(events_df),
            "total_suppliers": len(suppliers_df),
            "output_directory": str(self.output_dir)
        }
        
        with open(self.output_dir / "data_summary.json", "w") as f:
            json.dump(summary, f, indent=2)
        
        print("\n✅ Data Generation Complete!")
        print(f"📁 Data saved to: {self.output_dir}")
        print(f"📊 Summary: {summary}")


def main():
    """Main function to run data generation."""
    generator = ECommerceDataGenerator()
    generator.generate_all_data()


if __name__ == "__main__":
    main()
