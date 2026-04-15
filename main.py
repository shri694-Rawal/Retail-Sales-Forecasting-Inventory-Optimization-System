"""
Main execution script for Retail Sales Forecasting & Inventory Optimization System
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data_generator import generate_synthetic_data
from preprocessing import preprocess_data
from train_model import train_forecasting_model
from inventory_optimization import optimize_inventory
from visualization import create_visualizations

def main():
    print("Starting Retail Sales Forecasting & Inventory Optimization System...")

    # Step 1: Generate synthetic data
    print("Step 1: Generating synthetic data...")
    data_path = generate_synthetic_data()
    print(f"Data generated and saved to: {data_path}")

    # Step 2: Preprocess data
    print("Step 2: Preprocessing data...")
    processed_data_path = preprocess_data(data_path)
    print(f"Data preprocessed and saved to: {processed_data_path}")

    # Step 3: Train forecasting model
    print("Step 3: Training forecasting model...")
    model_path = train_forecasting_model(processed_data_path)
    print(f"Model trained and saved to: {model_path}")

    # Step 4: Optimize inventory
    print("Step 4: Optimizing inventory...")
    recommendations_path = optimize_inventory(processed_data_path, model_path)
    print(f"Inventory recommendations generated: {recommendations_path}")

    # Step 5: Create visualizations
    print("Step 5: Creating visualizations...")
    create_visualizations(processed_data_path, model_path)
    print("Visualizations created in outputs/ directory")

    print("System execution completed successfully!")
    print("Launch dashboard with: streamlit run app/dashboard.py")

if __name__ == "__main__":
    main()