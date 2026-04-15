# QUICK START GUIDE

## Installation (5 minutes)

```bash
# Navigate to project
cd "c:\Users\Admin\Desktop\Retail Sales Forecasting and Inventory Optimization"

# Create virtual environment
python -m venv retail_env

# Activate it
retail_env\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Running the Project (10 minutes)

### Option 1: Run Everything
```bash
python main.py
```
This runs all steps automatically.

### Option 2: Run Step by Step
```bash
# Generate synthetic data
python src/data_generator.py

# Preprocess and engineer features
python src/preprocessing.py

# Train forecasting model
python src/train_model.py

# Calculate inventory optimization
python src/inventory_optimization.py

# Create visualizations
python src/visualization.py
```

### Option 3: Launch Interactive Dashboard
```bash
streamlit run app/dashboard.py
```
Opens browser at http://localhost:8501

## What You'll See

### After Running:
✅ `data/retail_sales_data.csv` - 36,500 sales records
✅ `data/processed_retail_data.csv` - Cleaned data with features
✅ `models/retail_forecast_model.pkl` - Trained ML model
✅ `outputs/inventory_recommendations.csv` - 100 optimization results
✅ 7 PNG visualization charts

### Key Outputs:
```
Model Performance: MAE=6.80, RMSE=9.95, R²=0.753
Inventory: 100 SKU-store combos optimized
Recommendations: Reorder points, safety stock, EOQ calculated
```

## Dashboard Features

1. **Overview** - Key metrics and dataset summary
2. **Sales Analysis** - Trends by category/store
3. **Forecasting** - Generate 7-day forecasts
4. **Inventory Optimization** - View optimization metrics
5. **Recommendations** - Browse all inventory suggestions

## File Descriptions

| File | Purpose |
|------|---------|
| `src/data_generator.py` | Creates realistic synthetic retail data |
| `src/preprocessing.py` | Cleans data and engineers features |
| `src/train_model.py` | Trains Random Forest forecasting model |
| `src/inventory_optimization.py` | Calculates reorder points & safety stock |
| `src/visualization.py` | Creates charts and plots |
| `app/dashboard.py` | Interactive Streamlit web dashboard |
| `main.py` | Orchestrates entire pipeline |

## Troubleshooting

**Virtual environment not activating**
- Windows: Use `retail_env\Scripts\activate`
- Mac/Linux: Use `source retail_env/bin/activate`

**Module not found errors**
- Ensure venv is activated (should see `(retail_env)` in prompt)
- Run `pip install -r requirements.txt` again

**Streamlit connection errors**
- Restart Streamlit: Close terminal, create new one, activate venv, rerun

**Slow model training**
- Normal - first training takes 1-2 minutes
- Already trained model loads instantly

## Project Statistics

- **Lines of Code:** 1000+
- **Data Records:** 36,500
- **Features Engineered:** 19
- **Model Accuracy:** 75.3%
- **Inventory Items:** 100 optimized
- **Visualizations:** 7 charts

## Next: Push to GitHub

```bash
git add .
git commit -m "Initial commit: Retail forecasting system"
git remote add origin https://github.com/YOUR_USERNAME/repo-name.git
git push -u origin main
```

**Ready to go! 🚀**
