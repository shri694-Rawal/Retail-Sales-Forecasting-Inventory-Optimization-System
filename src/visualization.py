"""
Visualization Module
Creates charts and graphs for the retail forecasting project
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import os
from datetime import datetime

def create_visualizations(data_path, model_path):
    """
    Create comprehensive visualizations for the project

    Parameters:
    data_path (str): Path to processed data
    model_path (str): Path to trained model
    """
    # Load data
    df = pd.read_csv(data_path, parse_dates=['date'])
    model_data = joblib.load(model_path)

    outputs_dir = 'outputs'
    images_dir = 'images'
    os.makedirs(outputs_dir, exist_ok=True)
    os.makedirs(images_dir, exist_ok=True)

    print("Creating visualizations...")

    # 1. Data Overview Plots
    create_data_overview_plots(df)

    # 2. Sales Analysis Plots
    create_sales_analysis_plots(df)

    # 3. Model Performance Plots (already created in train_model.py)
    # They should be in outputs directory

    # 4. Inventory Analysis Plots
    create_inventory_plots(df)

    # 5. Forecast vs Actual Comparison (if available)
    create_forecast_comparison_plots(df, model_data)

    print("All visualizations created successfully!")

def create_data_overview_plots(df):
    """Create data overview visualizations"""
    images_dir = 'images'

    # Dataset summary
    plt.figure(figsize=(12, 8))

    # Sales distribution
    plt.subplot(2, 3, 1)
    plt.hist(df['qty_sold'], bins=50, alpha=0.7, edgecolor='black')
    plt.xlabel('Quantity Sold')
    plt.ylabel('Frequency')
    plt.title('Sales Distribution')
    plt.grid(True, alpha=0.3)

    # Sales by category
    plt.subplot(2, 3, 2)
    category_sales = df.groupby('category')['qty_sold'].sum().sort_values(ascending=True)
    category_sales.plot(kind='barh')
    plt.xlabel('Total Sales')
    plt.title('Sales by Category')
    plt.grid(True, alpha=0.3)

    # Sales by store
    plt.subplot(2, 3, 3)
    store_sales = df.groupby('store_name')['qty_sold'].sum().sort_values(ascending=True)
    store_sales.plot(kind='barh')
    plt.xlabel('Total Sales')
    plt.title('Sales by Store')
    plt.grid(True, alpha=0.3)

    # Daily sales trend (sample)
    plt.subplot(2, 3, 4)
    daily_sales = df.groupby('date')['qty_sold'].sum()
    daily_sales.plot(figsize=(10, 4))
    plt.xlabel('Date')
    plt.ylabel('Total Daily Sales')
    plt.title('Daily Sales Trend')
    plt.grid(True, alpha=0.3)

    # Sales by day of week
    plt.subplot(2, 3, 5)
    dow_sales = df.groupby('day_of_week')['qty_sold'].mean()
    dow_names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    plt.bar(dow_names, dow_sales)
    plt.xlabel('Day of Week')
    plt.ylabel('Average Sales')
    plt.title('Average Sales by Day')
    plt.grid(True, alpha=0.3)

    # Promotion impact
    plt.subplot(2, 3, 6)
    promo_sales = df.groupby('on_promo')['qty_sold'].mean()
    promo_labels = ['No Promotion', 'On Promotion']
    plt.bar(promo_labels, promo_sales)
    plt.ylabel('Average Sales')
    plt.title('Promotion Impact')
    plt.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(os.path.join(images_dir, 'data_overview.png'), dpi=300, bbox_inches='tight')
    plt.close()

def create_sales_analysis_plots(df):
    """Create sales analysis visualizations"""
    images_dir = 'images'

    # Monthly sales trend
    plt.figure(figsize=(15, 10))

    # Overall monthly trend
    plt.subplot(3, 2, 1)
    monthly_sales = df.groupby(['year', 'month'])['qty_sold'].sum().reset_index()
    monthly_sales['date'] = pd.to_datetime(monthly_sales[['year', 'month']].assign(day=1))
    plt.plot(monthly_sales['date'], monthly_sales['qty_sold'], marker='o')
    plt.xlabel('Month')
    plt.ylabel('Total Sales')
    plt.title('Monthly Sales Trend')
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)

    # Seasonal pattern (by month)
    plt.subplot(3, 2, 2)
    month_avg = df.groupby('month')['qty_sold'].mean()
    month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                   'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    plt.plot(month_names, month_avg, marker='o', linewidth=2)
    plt.xlabel('Month')
    plt.ylabel('Average Sales')
    plt.title('Seasonal Sales Pattern')
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)

    # Top products
    plt.subplot(3, 2, 3)
    top_products = df.groupby('product_name')['qty_sold'].sum().nlargest(10).sort_values(ascending=True)
    top_products.plot(kind='barh')
    plt.xlabel('Total Sales')
    plt.title('Top 10 Products by Sales')
    plt.grid(True, alpha=0.3)

    # Category performance
    plt.subplot(3, 2, 4)
    category_performance = df.groupby('category').agg({
        'qty_sold': ['sum', 'mean', 'std']
    }).round(2)
    category_performance.columns = ['total_sales', 'avg_sales', 'std_sales']
    category_performance = category_performance.sort_values('total_sales', ascending=True)
    category_performance['total_sales'].plot(kind='barh')
    plt.xlabel('Total Sales')
    plt.title('Category Performance')
    plt.grid(True, alpha=0.3)

    # Demand variability by category
    plt.subplot(3, 2, 5)
    variability = df.groupby('category')['qty_sold'].std() / df.groupby('category')['qty_sold'].mean()
    variability = variability.sort_values(ascending=True)
    variability.plot(kind='barh')
    plt.xlabel('Coefficient of Variation')
    plt.title('Demand Variability by Category')
    plt.grid(True, alpha=0.3)

    # Zero demand analysis
    plt.subplot(3, 2, 6)
    zero_demand_pct = df.groupby('category')['is_zero_demand'].mean() * 100
    zero_demand_pct = zero_demand_pct.sort_values(ascending=True)
    zero_demand_pct.plot(kind='barh')
    plt.xlabel('Percentage of Zero Demand Days')
    plt.title('Intermittent Demand by Category')
    plt.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(os.path.join(images_dir, 'sales_analysis.png'), dpi=300, bbox_inches='tight')
    plt.close()

def create_inventory_plots(df):
    """Create inventory-related visualizations"""
    images_dir = 'images'

    plt.figure(figsize=(12, 8))

    # Stock levels distribution
    plt.subplot(2, 3, 1)
    plt.hist(df['stock_on_hand'], bins=30, alpha=0.7, edgecolor='black')
    plt.xlabel('Stock on Hand')
    plt.ylabel('Frequency')
    plt.title('Stock Level Distribution')
    plt.grid(True, alpha=0.3)

    # Stock vs Sales correlation
    plt.subplot(2, 3, 2)
    plt.scatter(df['stock_on_hand'], df['qty_sold'], alpha=0.5)
    plt.xlabel('Stock on Hand')
    plt.ylabel('Quantity Sold')
    plt.title('Stock vs Sales Relationship')
    plt.grid(True, alpha=0.3)

    # Stockout frequency by category
    plt.subplot(2, 3, 3)
    stockout_rate = df.groupby('category')['stockout_flag'].mean() * 100
    stockout_rate = stockout_rate.sort_values(ascending=True)
    stockout_rate.plot(kind='barh')
    plt.xlabel('Stockout Rate (%)')
    plt.title('Stockout Rate by Category')
    plt.grid(True, alpha=0.3)

    # Average stock by store
    plt.subplot(2, 3, 4)
    avg_stock_store = df.groupby('store_name')['stock_on_hand'].mean().sort_values(ascending=True)
    avg_stock_store.plot(kind='barh')
    plt.xlabel('Average Stock Level')
    plt.title('Average Stock by Store')
    plt.grid(True, alpha=0.3)

    # Rolling demand variability
    plt.subplot(2, 3, 5)
    sample_products = df['product_id'].unique()[:5]  # Sample 5 products
    for pid in sample_products:
        product_data = df[df['product_id'] == pid].sort_values('date')
        if len(product_data) > 30:
            plt.plot(product_data['date'], product_data['demand_std_30d'], label=f'Product {pid}', alpha=0.7)

    plt.xlabel('Date')
    plt.ylabel('30-Day Demand Std Dev')
    plt.title('Demand Variability Over Time')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)

    # Intermittency analysis
    plt.subplot(2, 3, 6)
    intermittency = df.groupby('product_id')['zero_demand_pct_30d'].mean()
    plt.hist(intermittency, bins=20, alpha=0.7, edgecolor='black')
    plt.xlabel('Zero Demand Percentage (30-day)')
    plt.ylabel('Number of Products')
    plt.title('Product Intermittency Distribution')
    plt.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(os.path.join(images_dir, 'inventory_analysis.png'), dpi=300, bbox_inches='tight')
    plt.close()

def create_forecast_comparison_plots(df, model_data):
    """Create forecast comparison visualizations"""
    images_dir = 'images'

    # This would require actual forecast data, for now create placeholder
    plt.figure(figsize=(10, 6))
    plt.text(0.5, 0.5, 'Forecast vs Actual Comparison\n(To be generated after running full pipeline)',
            horizontalalignment='center', verticalalignment='center',
            fontsize=14, transform=plt.gca().transAxes)
    plt.title('Forecast Analysis')
    plt.axis('off')
    plt.savefig(os.path.join(images_dir, 'forecast_comparison.png'), dpi=300, bbox_inches='tight')
    plt.close()

if __name__ == "__main__":
    # Default paths
    data_path = 'data/processed_retail_data.csv'
    model_path = 'models/retail_forecast_model.pkl'
    create_visualizations(data_path, model_path)