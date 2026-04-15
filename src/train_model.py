"""
Model Training Module
Trains forecasting models for retail sales prediction
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, GroupShuffleSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import os
import matplotlib.pyplot as plt
import seaborn as sns

def train_forecasting_model(data_path, model_type='random_forest'):
    """
    Train a forecasting model on the processed data

    Parameters:
    data_path (str): Path to processed data CSV
    model_type (str): Type of model to train

    Returns:
    str: Path to saved model
    """
    # Load processed data
    df = pd.read_csv(data_path, parse_dates=['date'])

    print(f"Loaded {len(df)} records for training")

    # Feature selection
    feature_cols = [
        'store_id', 'product_id', 'price', 'on_promo', 'discount_pct',
        'stock_on_hand', 'month', 'day_of_week', 'week_of_year',
        'is_weekend', 'quarter', 'is_holiday_season',
        'rolling_avg_7d', 'rolling_avg_30d', 'sales_lag_1', 'sales_lag_7', 'sales_lag_30',
        'demand_std_30d', 'zero_demand_pct_30d'
    ]

    target_col = 'qty_sold'

    # Prepare features and target
    X = df[feature_cols]
    y = df[target_col]

    # Create group column for store-product combinations
    df['group'] = df['store_id'].astype(str) + '_' + df['product_id'].astype(str)

    # Split data using GroupShuffleSplit to maintain group integrity
    gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    train_idx, test_idx = next(gss.split(X, y, groups=df['group']))

    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

    print(f"Training set: {len(X_train)} samples")
    print(f"Test set: {len(X_test)} samples")

    # Train model
    if model_type == 'random_forest':
        model = RandomForestRegressor(
            n_estimators=50,
            max_depth=10,
            random_state=42,
            n_jobs=1
        )
    else:
        raise ValueError(f"Unsupported model type: {model_type}")

    print("Training model...")
    model.fit(X_train, y_train)

    # Make predictions
    y_pred = model.predict(X_test)

    # Evaluate model
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    r2 = r2_score(y_test, y_pred)

    print("\nModel Performance:")
    print(f"MAE: {mae:.2f}")
    print(f"RMSE: {rmse:.2f}")
    print(f"R²: {r2:.3f}")

    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)

    print("\nTop 10 Feature Importances:")
    print(feature_importance.head(10))

    # Save model
    models_dir = 'models'
    os.makedirs(models_dir, exist_ok=True)
    model_path = os.path.join(models_dir, 'retail_forecast_model.pkl')

    model_data = {
        'model': model,
        'feature_columns': feature_cols,
        'performance': {
            'mae': mae,
            'rmse': rmse,
            'r2': r2
        },
        'feature_importance': feature_importance
    }

    joblib.dump(model_data, model_path)
    print(f"\nModel saved to: {model_path}")

    # Create performance plots
    create_performance_plots(y_test, y_pred, mae, rmse, r2)

    return model_path

def create_performance_plots(y_true, y_pred, mae, rmse, r2):
    """Create and save performance visualization plots"""
    outputs_dir = 'outputs'
    os.makedirs(outputs_dir, exist_ok=True)

    # Actual vs Predicted plot
    plt.figure(figsize=(10, 6))
    plt.scatter(y_true, y_pred, alpha=0.5)
    plt.plot([y_true.min(), y_true.max()], [y_true.min(), y_true.max()], 'r--', lw=2)
    plt.xlabel('Actual Sales')
    plt.ylabel('Predicted Sales')
    plt.title(f'Actual vs Predicted Sales\nMAE: {mae:.2f}, RMSE: {rmse:.2f}, R²: {r2:.3f}')
    plt.grid(True)
    plt.savefig(os.path.join(outputs_dir, 'actual_vs_predicted.png'), dpi=300, bbox_inches='tight')
    plt.close()

    # Residual plot
    residuals = y_true - y_pred
    plt.figure(figsize=(10, 6))
    plt.scatter(y_pred, residuals, alpha=0.5)
    plt.axhline(y=0, color='r', linestyle='--')
    plt.xlabel('Predicted Sales')
    plt.ylabel('Residuals')
    plt.title('Residual Plot')
    plt.grid(True)
    plt.savefig(os.path.join(outputs_dir, 'residual_plot.png'), dpi=300, bbox_inches='tight')
    plt.close()

    # Prediction error distribution
    plt.figure(figsize=(10, 6))
    plt.hist(residuals, bins=50, alpha=0.7, edgecolor='black')
    plt.xlabel('Prediction Error')
    plt.ylabel('Frequency')
    plt.title('Prediction Error Distribution')
    plt.grid(True)
    plt.savefig(os.path.join(outputs_dir, 'error_distribution.png'), dpi=300, bbox_inches='tight')
    plt.close()

if __name__ == "__main__":
    # Default data path
    data_path = 'data/processed_retail_data.csv'
    train_forecasting_model(data_path)