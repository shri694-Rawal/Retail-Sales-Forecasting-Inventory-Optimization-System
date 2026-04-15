"""
Data Generator Module
Generates synthetic retail sales data for simulation
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_synthetic_data(num_stores=5, num_products=20, days=365):
    """
    Generate synthetic retail sales data

    Parameters:
    num_stores (int): Number of stores
    num_products (int): Number of products
    days (int): Number of days of data

    Returns:
    str: Path to generated CSV file
    """
    np.random.seed(42)  # For reproducible results

    # Create date range
    start_date = datetime(2023, 1, 1)
    dates = [start_date + timedelta(days=i) for i in range(days)]

    # Product categories and their base demand patterns
    categories = {
        'Electronics': {'base_demand': 15, 'seasonal_factor': 1.2},
        'Clothing': {'base_demand': 25, 'seasonal_factor': 1.5},
        'Groceries': {'base_demand': 50, 'seasonal_factor': 0.8},
        'Home & Garden': {'base_demand': 20, 'seasonal_factor': 1.1},
        'Books': {'base_demand': 10, 'seasonal_factor': 0.9}
    }

    # Generate products
    products = []
    product_id = 1
    for category, params in categories.items():
        for i in range(num_products // len(categories)):
            products.append({
                'product_id': product_id,
                'product_name': f'{category} Product {i+1}',
                'category': category,
                'base_price': np.random.uniform(10, 200),
                'base_demand': params['base_demand'],
                'seasonal_factor': params['seasonal_factor']
            })
            product_id += 1

    # Generate stores
    stores = []
    for i in range(num_stores):
        stores.append({
            'store_id': i + 1,
            'store_name': f'Store {i+1}',
            'location': f'City {i+1}',
            'size': np.random.choice(['Small', 'Medium', 'Large'])
        })

    # Generate sales data
    sales_data = []

    for date in dates:
        day_of_week = date.weekday()  # 0=Monday, 6=Sunday
        month = date.month
        day_of_year = date.timetuple().tm_yday

        # Seasonal factors
        weekly_pattern = [0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.0]  # Weekend boost
        monthly_pattern = [1.0, 0.9, 1.0, 1.1, 1.2, 1.3, 1.2, 1.1, 1.0, 1.1, 1.4, 1.5]  # Holiday seasons

        seasonal_multiplier = weekly_pattern[day_of_week] * monthly_pattern[month-1]

        for store in stores:
            store_multiplier = 1.0
            if store['size'] == 'Large':
                store_multiplier = 1.2
            elif store['size'] == 'Small':
                store_multiplier = 0.8

            for product in products:
                # Base demand with variations
                base_demand = product['base_demand'] * store_multiplier * seasonal_multiplier

                # Add randomness
                demand_variation = np.random.normal(0, 0.3)  # 30% standard deviation
                final_demand = max(0, base_demand * (1 + demand_variation))

                # Round to integer
                qty_sold = int(np.round(final_demand))

                # Add promotional data (random promotions)
                on_promo = np.random.choice([0, 1], p=[0.85, 0.15])
                discount_pct = np.random.uniform(0, 0.5) if on_promo else 0
                price = product['base_price'] * (1 - discount_pct)

                # Stock levels (simulated)
                stock_on_hand = int(np.random.uniform(50, 200))

                sales_data.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'store_id': store['store_id'],
                    'store_name': store['store_name'],
                    'product_id': product['product_id'],
                    'product_name': product['product_name'],
                    'category': product['category'],
                    'qty_sold': qty_sold,
                    'price': round(price, 2),
                    'on_promo': on_promo,
                    'discount_pct': round(discount_pct, 2),
                    'stock_on_hand': stock_on_hand,
                    'stockout_flag': 1 if qty_sold > stock_on_hand else 0
                })

    # Create DataFrame
    df = pd.DataFrame(sales_data)

    # Save to CSV
    data_dir = 'data'
    os.makedirs(data_dir, exist_ok=True)
    file_path = os.path.join(data_dir, 'retail_sales_data.csv')
    df.to_csv(file_path, index=False)

    print(f"Generated {len(df)} sales records for {len(products)} products across {len(stores)} stores over {days} days")

    return file_path

if __name__ == "__main__":
    generate_synthetic_data()