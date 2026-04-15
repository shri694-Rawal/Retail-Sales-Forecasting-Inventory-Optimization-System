"""
Inventory Optimization Module
Calculates optimal inventory levels and reorder points
"""
import pandas as pd
import numpy as np
from scipy.stats import norm
import joblib
import os

def optimize_inventory(data_path, model_path):
    """
    Optimize inventory levels using forecasting results

    Parameters:
    data_path (str): Path to processed data
    model_path (str): Path to trained model

    Returns:
    str: Path to inventory recommendations CSV
    """
    # Load data and model
    df = pd.read_csv(data_path, parse_dates=['date'])
    model_data = joblib.load(model_path)
    model = model_data['model']
    feature_cols = model_data['feature_columns']

    print("Optimizing inventory for all store-product combinations...")

    # Get unique store-product combinations
    unique_combinations = df[['store_id', 'product_id', 'store_name', 'product_name', 'category']].drop_duplicates()

    # Inventory optimization parameters (can be adjusted)
    SERVICE_LEVEL = 0.95  # 95% service level
    LEAD_TIME_DAYS = 7    # 7-day lead time
    ORDERING_COST = 50    # Cost per order
    HOLDING_COST_RATE = 0.2  # 20% annual holding cost rate

    recommendations = []

    for _, combo in unique_combinations.iterrows():
        store_id = combo['store_id']
        product_id = combo['product_id']

        # Filter data for this combination
        combo_data = df[(df['store_id'] == store_id) & (df['product_id'] == product_id)].copy()

        if len(combo_data) < 30:  # Skip if insufficient data
            continue

        # Sort by date
        combo_data = combo_data.sort_values('date')

        # Get latest data point for current state
        latest_data = combo_data.iloc[-1]

        # Prepare features for forecasting (use latest available data)
        forecast_features = latest_data[feature_cols].to_dict()

        # Generate forecast for lead time period
        forecast_demand = []

        # Simple forecasting: use model prediction for next LEAD_TIME_DAYS
        for day in range(LEAD_TIME_DAYS):
            # Update time-based features for forecasting
            forecast_date = latest_data['date'] + pd.Timedelta(days=day+1)
            forecast_features.update({
                'month': forecast_date.month,
                'day_of_week': forecast_date.dayofweek,
                'week_of_year': forecast_date.isocalendar().week,
                'is_weekend': 1 if forecast_date.dayofweek >= 5 else 0,
                'quarter': forecast_date.quarter,
                'is_holiday_season': 1 if forecast_date.month in [11, 12] else 0
            })

            # Create feature array
            X_forecast = pd.DataFrame([forecast_features])[feature_cols]

            # Predict demand
            pred_demand = max(0, model.predict(X_forecast)[0])
            forecast_demand.append(pred_demand)

        # Calculate inventory metrics
        avg_daily_demand = np.mean(combo_data['qty_sold'].tail(30))  # Last 30 days average
        demand_std = np.std(combo_data['qty_sold'].tail(30))  # Demand variability

        # Expected demand during lead time
        expected_lead_time_demand = np.sum(forecast_demand)

        # Safety stock calculation
        z_score = norm.ppf(SERVICE_LEVEL)
        safety_stock = z_score * demand_std * np.sqrt(LEAD_TIME_DAYS)

        # Reorder point
        reorder_point = expected_lead_time_demand + safety_stock

        # Economic Order Quantity (EOQ)
        annual_demand = avg_daily_demand * 365
        unit_cost = latest_data['price']

        if unit_cost > 0 and annual_demand > 0:
            holding_cost = unit_cost * HOLDING_COST_RATE
            eoq = np.sqrt((2 * annual_demand * ORDERING_COST) / holding_cost)
        else:
            eoq = expected_lead_time_demand

        # Current stock level
        current_stock = latest_data['stock_on_hand']

        # Recommended order quantity
        order_quantity = max(0, reorder_point - current_stock)
        order_quantity = max(order_quantity, eoq)  # Don't order less than EOQ

        # Calculate potential savings/costs
        holding_cost_daily = (current_stock * unit_cost * HOLDING_COST_RATE) / 365
        stockout_cost_estimate = (avg_daily_demand * unit_cost * 0.1)  # Assume 10% of sales value as stockout cost

        recommendations.append({
            'store_id': store_id,
            'store_name': combo['store_name'],
            'product_id': product_id,
            'product_name': combo['product_name'],
            'category': combo['category'],
            'current_stock': current_stock,
            'avg_daily_demand': round(avg_daily_demand, 2),
            'demand_std': round(demand_std, 2),
            'expected_lead_time_demand': round(expected_lead_time_demand, 2),
            'safety_stock': round(safety_stock, 2),
            'reorder_point': round(reorder_point, 2),
            'eoq': round(eoq, 2),
            'recommended_order_qty': round(order_quantity, 2),
            'service_level_target': SERVICE_LEVEL,
            'lead_time_days': LEAD_TIME_DAYS,
            'estimated_holding_cost_daily': round(holding_cost_daily, 2),
            'estimated_stockout_cost_daily': round(stockout_cost_estimate, 2),
            'forecast_accuracy': model_data['performance']['mae']  # Include model performance
        })

    # Create recommendations DataFrame
    rec_df = pd.DataFrame(recommendations)

    # Save recommendations
    outputs_dir = 'outputs'
    os.makedirs(outputs_dir, exist_ok=True)
    rec_path = os.path.join(outputs_dir, 'inventory_recommendations.csv')
    rec_df.to_csv(rec_path, index=False)

    print(f"Generated {len(rec_df)} inventory recommendations")
    print(f"Saved to: {rec_path}")

    # Print summary statistics
    print("\nInventory Optimization Summary:")
    print(f"Average reorder point: {rec_df['reorder_point'].mean():.1f}")
    print(f"Average safety stock: {rec_df['safety_stock'].mean():.1f}")
    print(f"Average EOQ: {rec_df['eoq'].mean():.1f}")
    print(f"Total recommended orders: {len(rec_df[rec_df['recommended_order_qty'] > 0])}")

    return rec_path

if __name__ == "__main__":
    # Default paths
    data_path = 'data/processed_retail_data.csv'
    model_path = 'models/retail_forecast_model.pkl'
    optimize_inventory(data_path, model_path)