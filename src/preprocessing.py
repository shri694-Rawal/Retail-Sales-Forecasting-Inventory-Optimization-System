"""
Preprocessing Module
Cleans and prepares retail sales data for analysis
"""
import pandas as pd
import numpy as np
import os
from datetime import datetime

def preprocess_data(data_path):
    """
    Preprocess the retail sales data

    Parameters:
    data_path (str): Path to the raw data CSV file

    Returns:
    str: Path to the processed data CSV file
    """
    # Load data
    df = pd.read_csv(data_path, parse_dates=['date'])

    print(f"Loaded {len(df)} records")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")

    # Basic data quality checks
    print("\n=== Data Quality Checks ===")
    duplicates = df.duplicated(['store_id', 'product_id', 'date']).sum()
    print(f"Duplicate records: {duplicates}")

    missing_values = df.isnull().sum()
    print(f"Missing values:\n{missing_values[missing_values > 0]}")

    negative_sales = (df['qty_sold'] < 0).sum()
    print(f"Negative sales quantities: {negative_sales}")

    # Remove duplicates
    if duplicates > 0:
        df = df.drop_duplicates(['store_id', 'product_id', 'date'])
        print(f"Removed {duplicates} duplicate records")

    # Handle missing values
    df['price'] = df['price'].fillna(df.groupby('product_id')['price'].transform('mean'))
    df['on_promo'] = df['on_promo'].fillna(0)
    df['discount_pct'] = df['discount_pct'].fillna(0)

    # Filter out stockout-censored demand (where stockout_flag = 1)
    stockout_records = (df['stockout_flag'] == 1).sum()
    if stockout_records > 0:
        df = df[df['stockout_flag'] == 0].copy()
        print(f"Removed {stockout_records} stockout-censored records")

    # Add time-based features
    df['year'] = df['date'].dt.year
    df['month'] = df['date'].dt.month
    df['day'] = df['date'].dt.day
    df['day_of_week'] = df['date'].dt.dayofweek  # 0=Monday, 6=Sunday
    df['week_of_year'] = df['date'].dt.isocalendar().week
    df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)

    # Add seasonal features
    df['quarter'] = df['date'].dt.quarter
    df['is_holiday_season'] = df['month'].isin([11, 12]).astype(int)  # Nov-Dec

    # Calculate some aggregate features
    # Rolling averages by product and store
    df = df.sort_values(['store_id', 'product_id', 'date'])

    # Group by store and product for rolling calculations
    grouped = df.groupby(['store_id', 'product_id'])

    # 7-day rolling average sales
    df['rolling_avg_7d'] = grouped['qty_sold'].transform(lambda x: x.shift(1).rolling(window=7, min_periods=1).mean())

    # 30-day rolling average sales
    df['rolling_avg_30d'] = grouped['qty_sold'].transform(lambda x: x.shift(1).rolling(window=30, min_periods=1).mean())

    # Lag features
    df['sales_lag_1'] = grouped['qty_sold'].shift(1)
    df['sales_lag_7'] = grouped['qty_sold'].shift(7)
    df['sales_lag_30'] = grouped['qty_sold'].shift(30)

    # Fill NaN values in new features
    df = df.fillna(0)

    # Calculate demand variability
    df['demand_std_30d'] = grouped['qty_sold'].transform(lambda x: x.shift(1).rolling(window=30, min_periods=1).std())
    df['demand_std_30d'] = df['demand_std_30d'].fillna(0)

    # Intermittency metric (percentage of zero-demand periods)
    df['is_zero_demand'] = (df['qty_sold'] == 0).astype(int)
    
    # Re-create grouped object to include new columns
    grouped = df.groupby(['store_id', 'product_id'])
    df['zero_demand_pct_30d'] = grouped['is_zero_demand'].transform(lambda x: x.shift(1).rolling(window=30, min_periods=1).mean())
    df['zero_demand_pct_30d'] = df['zero_demand_pct_30d'].fillna(0)

    print(f"\nProcessed data shape: {df.shape}")
    print(f"Unique stores: {df['store_id'].nunique()}")
    print(f"Unique products: {df['product_id'].nunique()}")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")

    # Save processed data
    processed_dir = 'data'
    os.makedirs(processed_dir, exist_ok=True)
    processed_path = os.path.join(processed_dir, 'processed_retail_data.csv')
    df.to_csv(processed_path, index=False)

    print(f"\nProcessed data saved to: {processed_path}")

    return processed_path

if __name__ == "__main__":
    # Default data path
    data_path = 'data/retail_sales_data.csv'
    preprocess_data(data_path)