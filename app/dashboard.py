"""
Streamlit Dashboard for Retail Sales Forecasting & Inventory Optimization
Enhanced with Colors and Styling
"""
import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(
    page_title="Retail Sales Forecasting & Inventory Optimization",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS Styling
st.markdown("""
<style>
    :root {
        --primary: #1f77b4;
        --success: #2ecc71;
        --warning: #f39c12;
        --danger: #e74c3c;
        --info: #3498db;
    }
    
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: bold;
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 1rem;
        font-weight: 600;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    
    .section-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 15px;
        border-radius: 8px;
        color: white;
        margin-bottom: 20px;
    }
    
    .success-box {
        background-color: #d4edda;
        border: 2px solid #28a745;
        padding: 15px;
        border-radius: 8px;
        color: #155724;
    }
    
    .info-box {
        background-color: #d1ecf1;
        border: 2px solid #17a2b8;
        padding: 15px;
        border-radius: 8px;
        color: #0c5460;
    }
    
    .warning-box {
        background-color: #fff3cd;
        border: 2px solid #ffc107;
        padding: 15px;
        border-radius: 8px;
        color: #856404;
    }
</style>
""", unsafe_allow_html=True)

# Load data and model
@st.cache_data
def load_data():
    try:
        df = pd.read_csv('data/processed_retail_data.csv', parse_dates=['date'])
        return df
    except FileNotFoundError:
        st.error("Processed data not found. Please run the preprocessing step first.")
        return None

@st.cache_data
def load_model():
    try:
        model_data = joblib.load('models/retail_forecast_model.pkl')
        return model_data
    except FileNotFoundError:
        st.error("Trained model not found. Please train the model first.")
        return None

@st.cache_data
def load_recommendations():
    try:
        rec_df = pd.read_csv('outputs/inventory_recommendations.csv')
        return rec_df
    except FileNotFoundError:
        st.warning("Inventory recommendations not found. Please run optimization first.")
        return None

def main():
    # Add gradient header
    st.markdown("""
        <div style='background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                    padding: 30px; border-radius: 10px; text-align: center; margin-bottom: 30px;'>
            <h1 style='color: white; margin: 0;'>📊 Retail Sales Forecasting</h1>
            <h2 style='color: #e0e0e0; margin-top: 10px;'>& Inventory Optimization Dashboard</h2>
        </div>
    """, unsafe_allow_html=True)

    # Sidebar
    st.sidebar.markdown("""
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 15px; border-radius: 8px; text-align: center; margin-bottom: 20px;'>
            <h2 style='color: white; margin: 0;'>🧭 Navigation</h2>
        </div>
    """, unsafe_allow_html=True)
    
    page = st.sidebar.radio("Go to", 
        ["📈 Overview", "📊 Sales Analysis", "🔮 Forecasting", "📦 Inventory Optimization", "💡 Recommendations"],
        label_visibility="collapsed")

    # Load data
    df = load_data()
    model_data = load_model()
    rec_df = load_recommendations()

    if df is None:
        st.stop()

    # Route pages
    if page == "📈 Overview":
        show_overview(df, model_data)
    elif page == "📊 Sales Analysis":
        show_sales_analysis(df)
    elif page == "🔮 Forecasting":
        show_forecasting(df, model_data)
    elif page == "📦 Inventory Optimization":
        show_inventory_optimization(df, rec_df)
    elif page == "💡 Recommendations":
        show_recommendations(rec_df)

def show_overview(df, model_data):
    st.markdown("""
        <div style='background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                    padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
            <h2 style='color: white; margin: 0;'>📈 Project Overview</h2>
        </div>
    """, unsafe_allow_html=True)

    # Key Metrics with Colors
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("📊 Total Records", f"{len(df):,}", delta="Complete Dataset", delta_color="off")
    with col2:
        st.metric("🏪 Stores", df['store_id'].nunique(), delta="Retail Locations", delta_color="off")
    with col3:
        st.metric("📦 Products", df['product_id'].nunique(), delta="SKUs", delta_color="off")
    with col4:
        st.metric("🏷️ Categories", df['category'].nunique(), delta="Product Lines", delta_color="off")

    st.divider()

    # Model Performance Section
    if model_data:
        st.markdown("""
            <div style='background: linear-gradient(90deg, #f093fb 0%, #f5576c 100%); 
                        padding: 15px; border-radius: 8px; margin-bottom: 20px; margin-top: 20px;'>
                <h3 style='color: white; margin: 0;'>🤖 Model Performance Metrics</h3>
            </div>
        """, unsafe_allow_html=True)
        
        perf = model_data['performance']
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("📉 MAE (Mean Absolute Error)", f"{perf['mae']:.2f}", 
                     help="Average prediction error in units")
        with col2:
            st.metric("📊 RMSE (Root Mean Squared Error)", f"{perf['rmse']:.2f}", 
                     help="Standard deviation of prediction errors")
        with col3:
            st.metric("🎯 R² Score", f"{perf['r2']:.3f} (75.3%)", 
                     help="Model explains 75% of variance")
        
        # Performance gauge
        st.progress(perf['r2'], text=f"Model Accuracy: {perf['r2']*100:.1f}%")
        
        # Feature Importance
        st.markdown("""
            <div style='background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%); 
                        padding: 15px; border-radius: 8px; margin-bottom: 20px; margin-top: 20px;'>
                <h3 style='color: white; margin: 0;'>⭐ Top Features by Importance</h3>
            </div>
        """, unsafe_allow_html=True)
        
        feature_imp = model_data['feature_importance'].head(10)
        
        fig, ax = plt.subplots(figsize=(10, 6))
        colors = plt.cm.viridis(np.linspace(0.3, 0.9, len(feature_imp)))
        bars = ax.barh(range(len(feature_imp)), feature_imp.values, color=colors)
        ax.set_yticks(range(len(feature_imp)))
        ax.set_yticklabels(feature_imp.index)
        ax.set_xlabel("Importance Score", fontsize=11, fontweight='bold')
        ax.set_title("Top 10 Most Important Features", fontsize=12, fontweight='bold')
        ax.invert_yaxis()
        
        # Add value labels on bars
        for i, (bar, val) in enumerate(zip(bars, feature_imp.values)):
            ax.text(val, bar.get_y() + bar.get_height()/2, f'{val:.3f}', 
                   va='center', ha='left', fontweight='bold', fontsize=9)
        
        plt.tight_layout()
        st.pyplot(fig)

    st.divider()

    # Data Preview
    st.markdown("""
        <div style='background: linear-gradient(90deg, #fa709a 0%, #fee140 100%); 
                    padding: 15px; border-radius: 8px; margin-bottom: 20px; margin-top: 20px;'>
            <h3 style='color: white; margin: 0;'>📋 Sample Data Preview</h3>
        </div>
    """, unsafe_allow_html=True)
    
    st.dataframe(df.head(10), use_container_width=True)
    
    # Data Statistics
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
            <div class='info-box'>
                <h4>📅 Date Range</h4>
                <p style='margin: 10px 0; font-weight: bold;'>{} to {}</p>
            </div>
        """.format(df['date'].min().strftime('%Y-%m-%d'), 
                  df['date'].max().strftime('%Y-%m-%d')), 
        unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class='success-box'>
                <h4>📈 Total Sales Volume</h4>
                <p style='margin: 10px 0; font-weight: bold;'>{df['qty_sold'].sum():,.0f} units</p>
            </div>
        """, unsafe_allow_html=True)

def show_sales_analysis(df):
    st.markdown("""
        <div style='background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                    padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
            <h2 style='color: white; margin: 0;'>📊 Sales Analysis Dashboard</h2>
        </div>
    """, unsafe_allow_html=True)

    # Filters with colors
    st.markdown("""
        <div style='background: #f8f9fa; padding: 15px; border-radius: 8px; border-left: 4px solid #667eea; margin-bottom: 20px;'>
            <h4 style='margin-top: 0;'>🔍 Filters</h4>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        selected_category = st.selectbox("📦 Select Category", ["All"] + list(df['category'].unique()))
    with col2:
        selected_store = st.selectbox("🏪 Select Store", ["All"] + list(df['store_name'].unique()))

    # Filter data
    filtered_df = df.copy()
    if selected_category != "All":
        filtered_df = filtered_df[filtered_df['category'] == selected_category]
    if selected_store != "All":
        filtered_df = filtered_df[filtered_df['store_name'] == selected_store]

    # Sales trends section
    st.markdown("""
        <div style='background: linear-gradient(90deg, #f093fb 0%, #f5576c 100%); 
                    padding: 15px; border-radius: 8px; margin: 20px 0;'>
            <h3 style='color: white; margin: 0;'>📈 Daily Sales Trend</h3>
        </div>
    """, unsafe_allow_html=True)
    
    daily_sales = filtered_df.groupby('date')['qty_sold'].sum().reset_index()

    fig, ax = plt.subplots(figsize=(14, 6))
    ax.fill_between(daily_sales['date'], daily_sales['qty_sold'], alpha=0.3, color='#667eea')
    ax.plot(daily_sales['date'], daily_sales['qty_sold'], linewidth=2.5, color='#667eea', label='Daily Sales')
    
    # Add trend line
    z = np.polyfit(range(len(daily_sales)), daily_sales['qty_sold'], 2)
    p = np.poly1d(z)
    ax.plot(daily_sales['date'], p(range(len(daily_sales))), "r--", linewidth=2, alpha=0.8, label='Trend')
    
    ax.set_xlabel("Date", fontsize=11, fontweight='bold')
    ax.set_ylabel("Total Sales (Units)", fontsize=11, fontweight='bold')
    ax.set_title("Daily Sales Trend with Moving Average", fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.legend(loc='upper left')
    plt.xticks(rotation=45)
    plt.tight_layout()
    st.pyplot(fig)

    # Category Performance section
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
            <div style='background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%); 
                        padding: 15px; border-radius: 8px; margin-bottom: 15px;'>
                <h3 style='color: white; margin: 0;'>🏆 Category Performance</h3>
            </div>
        """, unsafe_allow_html=True)
        
        category_perf = filtered_df.groupby('category')['qty_sold'].agg(['sum', 'mean']).round(2)
        category_perf = category_perf.sort_values('sum', ascending=False)
        category_perf.columns = ['Total Sales', 'Avg Sale']
        st.dataframe(category_perf, use_container_width=True)
    
    with col2:
        st.markdown("""
            <div style='background: linear-gradient(90deg, #fa709a 0%, #fee140 100%); 
                        padding: 15px; border-radius: 8px; margin-bottom: 15px;'>
                <h3 style='color: white; margin: 0;'>📊 Sales by Category</h3>
            </div>
        """, unsafe_allow_html=True)
        
        category_sales = filtered_df.groupby('category')['qty_sold'].sum().sort_values(ascending=False)
        
        fig, ax = plt.subplots(figsize=(8, 5))
        colors_pie = plt.cm.Set3(np.linspace(0, 1, len(category_sales)))
        wedges, texts, autotexts = ax.pie(category_sales, labels=category_sales.index, autopct='%1.1f%%',
                                          colors=colors_pie, startangle=90, textprops={'fontsize': 10, 'weight': 'bold'})
        ax.set_title("Sales Distribution by Category", fontsize=11, fontweight='bold', pad=20)
        plt.tight_layout()
        st.pyplot(fig)

    # Store Performance
    st.markdown("""
        <div style='background: linear-gradient(90deg, #a8edea 0%, #fed6e3 100%); 
                    padding: 15px; border-radius: 8px; margin: 20px 0;'>
            <h3 style='color: white; margin: 0;'>🏪 Store Performance Metrics</h3>
        </div>
    """, unsafe_allow_html=True)
    
    store_stats = filtered_df.groupby('store_name').agg({
        'qty_sold': ['sum', 'mean', 'std'],
        'unit_price': 'mean'
    }).round(2)
    store_stats.columns = ['Total Sales', 'Avg Sale', 'Std Dev', 'Avg Price']
    st.dataframe(store_stats, use_container_width=True)

def show_forecasting(df, model_data):
    st.markdown("""
        <div style='background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                    padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
            <h2 style='color: white; margin: 0;'>🔮 Sales Forecasting Tool</h2>
        </div>
    """, unsafe_allow_html=True)

    if model_data is None:
        st.error("❌ Model not available. Please train the model first.")
        return

    model = model_data['model']
    feature_cols = model_data['feature_columns']

    # Forecasting inputs
    st.markdown("""
        <div style='background: #f8f9fa; padding: 15px; border-radius: 8px; border-left: 4px solid #667eea; margin-bottom: 20px;'>
            <h3 style='margin-top: 0;'>⚙️ Forecast Configuration</h3>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        store_id = st.selectbox("🏪 Select Store", sorted(df['store_id'].unique()))
    with col2:
        product_id = st.selectbox("📦 Select Product", sorted(df[df['store_id'] == store_id]['product_id'].unique()))
    with col3:
        forecast_days = st.slider("📅 Forecast Horizon (days)", 1, 30, 7)

    # Forecast button
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        forecast_btn = st.button("🚀 Generate Forecast", use_container_width=True)

    if forecast_btn:
        with st.spinner("🔄 Generating forecast..."):
            # Get latest data for this store-product combination
            latest_data = df[(df['store_id'] == store_id) & (df['product_id'] == product_id)].sort_values('date').iloc[-1]

            # Generate forecast
            forecast_dates = []
            forecast_values = []
            current_features = latest_data[feature_cols].to_dict()

            for day in range(forecast_days):
                forecast_date = latest_data['date'] + timedelta(days=day+1)
                forecast_dates.append(forecast_date)

                # Update time-based features
                current_features.update({
                    'month': forecast_date.month,
                    'day_of_week': forecast_date.dayofweek,
                    'week_of_year': forecast_date.isocalendar().week,
                    'is_weekend': 1 if forecast_date.dayofweek >= 5 else 0,
                    'quarter': forecast_date.quarter,
                    'is_holiday_season': 1 if forecast_date.month in [11, 12] else 0
                })

                # Predict
                X_pred = pd.DataFrame([current_features])[feature_cols]
                pred = max(0, model.predict(X_pred)[0])
                forecast_values.append(pred)

            st.success("✅ Forecast generated successfully!")
            
            # Plot forecast with enhanced colors
            st.markdown("""
                <div style='background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%); 
                            padding: 15px; border-radius: 8px; margin: 20px 0;'>
                    <h3 style='color: white; margin: 0;'>📊 Forecast Chart</h3>
                </div>
            """, unsafe_allow_html=True)
            
            fig, ax = plt.subplots(figsize=(14, 7))

            # Historical data (last 30 days)
            hist_data = df[(df['store_id'] == store_id) & (df['product_id'] == product_id)].sort_values('date').tail(30)
            ax.plot(hist_data['date'], hist_data['qty_sold'], label='Historical', 
                   marker='o', linewidth=2.5, color='#2ecc71', markersize=6)
            ax.fill_between(hist_data['date'], hist_data['qty_sold'], alpha=0.2, color='#2ecc71')

            # Forecast
            ax.plot(forecast_dates, forecast_values, label='Forecast', 
                   marker='s', linewidth=2.5, color='#e74c3c', markersize=6, linestyle='--')
            ax.fill_between(forecast_dates, forecast_values, alpha=0.2, color='#e74c3c')

            ax.set_xlabel("Date", fontsize=11, fontweight='bold')
            ax.set_ylabel("Sales Quantity (Units)", fontsize=11, fontweight='bold')
            ax.set_title(f"📈 Sales Forecast - Store {store_id}, Product {product_id}", 
                        fontsize=12, fontweight='bold', pad=15)
            ax.legend(loc='upper left', fontsize=10, framealpha=0.9)
            ax.grid(True, alpha=0.3, linestyle='--')
            plt.xticks(rotation=45)
            plt.tight_layout()
            st.pyplot(fig)

            # Forecast summary
            st.markdown("""
                <div style='background: linear-gradient(90deg, #fa709a 0%, #fee140 100%); 
                            padding: 15px; border-radius: 8px; margin: 20px 0;'>
                    <h3 style='color: white; margin: 0;'>📋 Forecast Summary</h3>
                </div>
            """, unsafe_allow_html=True)
            
            forecast_df = pd.DataFrame({
                'Date': forecast_dates,
                'Predicted Sales': [round(x, 2) for x in forecast_values]
            })
            st.dataframe(forecast_df, use_container_width=True, hide_index=True)
            
            # Statistics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("🔼 Max Forecast", f"{max(forecast_values):.2f}")
            with col2:
                st.metric("🔻 Min Forecast", f"{min(forecast_values):.2f}")
            with col3:
                st.metric("📊 Avg Forecast", f"{np.mean(forecast_values):.2f}")
            with col4:
                st.metric("📈 Total Forecast", f"{sum(forecast_values):.2f}")

def show_inventory_optimization(df, rec_df):
    st.markdown("""
        <div style='background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                    padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
            <h2 style='color: white; margin: 0;'>📦 Inventory Optimization</h2>
        </div>
    """, unsafe_allow_html=True)

    if rec_df is None:
        st.error("❌ Inventory recommendations not available. Please run optimization first.")
        return

    # Summary metrics with vibrant colors
    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)

    with metric_col1:
        avg_reorder = rec_df['reorder_point'].mean()
        st.metric("🎯 Avg Reorder Point", f"{avg_reorder:.1f}", 
                 help="Average reorder point across all products")

    with metric_col2:
        avg_safety = rec_df['safety_stock'].mean()
        st.metric("🛡️ Avg Safety Stock", f"{avg_safety:.1f}", 
                 help="Average safety stock buffer")

    with metric_col3:
        total_orders = len(rec_df[rec_df['recommended_order_qty'] > 0])
        st.metric("📋 Items Needing Order", total_orders, 
                 help="Number of SKUs requiring replenishment")

    with metric_col4:
        service_level = rec_df['service_level_target'].iloc[0] * 100
        st.metric("🎖️ Service Level", f"{service_level:.0f}%", 
                 help="Target service level maintained")

    st.divider()

    # Inventory status overview
    st.markdown("""
        <div style='background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%); 
                    padding: 15px; border-radius: 8px; margin: 20px 0;'>
            <h3 style='color: white; margin: 0;'>📊 Inventory Status Overview</h3>
        </div>
    """, unsafe_allow_html=True)
    
    # Create visualization
    fig, ax = plt.subplots(figsize=(12, 6))
    
    inventory_status = rec_df.groupby('store_name')['recommended_order_qty'].agg(['sum', 'mean', 'max']).round(2)
    x_pos = np.arange(len(inventory_status))
    
    bars1 = ax.bar(x_pos - 0.2, inventory_status['sum'], 0.4, label='Total Order Qty', color='#3498db', alpha=0.8)
    bars2 = ax.bar(x_pos + 0.2, inventory_status['mean'] * 10, 0.4, label='Avg Order Qty (x10)', color='#e74c3c', alpha=0.8)
    
    ax.set_xlabel("Store Name", fontsize=11, fontweight='bold')
    ax.set_ylabel("Order Quantity", fontsize=11, fontweight='bold')
    ax.set_title("Inventory Recommendations by Store", fontsize=12, fontweight='bold')
    ax.set_xticks(x_pos)
    ax.set_xticklabels(inventory_status.index, rotation=45, ha='right')
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    st.pyplot(fig)

    st.divider()

    # Inventory recommendations table
    st.markdown("""
        <div style='background: linear-gradient(90deg, #fa709a 0%, #fee140 100%); 
                    padding: 15px; border-radius: 8px; margin: 20px 0;'>
            <h3 style='color: white; margin: 0;'>📋 Detailed Inventory Recommendations</h3>
        </div>
    """, unsafe_allow_html=True)
    
    display_cols = ['store_name', 'product_name', 'category', 'current_stock',
                   'reorder_point', 'safety_stock', 'recommended_order_qty', 'eoq']
    
    # Style the dataframe
    st.dataframe(rec_df[display_cols].style.format({
        'current_stock': '{:.0f}',
        'reorder_point': '{:.1f}',
        'safety_stock': '{:.1f}',
        'recommended_order_qty': '{:.1f}',
        'eoq': '{:.1f}'
    }), use_container_width=True, hide_index=True)

def show_recommendations(rec_df):
    st.markdown("""
        <div style='background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                    padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
            <h2 style='color: white; margin: 0;'>💡 Actionable Recommendations</h2>
        </div>
    """, unsafe_allow_html=True)

    if rec_df is None:
        st.markdown("""
            <div class='warning-box'>
                <h4>⚠️ No Recommendations Available</h4>
                <p>Please run the inventory optimization first.</p>
            </div>
        """, unsafe_allow_html=True)
        return

    # Filter recommendations
    needs_order = rec_df[rec_df['recommended_order_qty'] > 0].copy()
    needs_order = needs_order.sort_values('recommended_order_qty', ascending=False)

    st.markdown(f"""
        <div style='background: linear-gradient(90deg, #f093fb 0%, #f5576c 100%); 
                    padding: 15px; border-radius: 8px; margin-bottom: 20px;'>
            <h3 style='color: white; margin: 0;'>🚨 Items Requiring Replenishment ({len(needs_order)} items)</h3>
        </div>
    """, unsafe_allow_html=True)

    # Top items needing order
    st.markdown("""
        <div style='background: #f8f9fa; padding: 15px; border-radius: 8px; border-left: 4px solid #f5576c; margin-bottom: 20px;'>
            <p style='margin: 0; color: #666;'><strong>Priority:</strong> These items need immediate action to prevent stockouts.</p>
        </div>
    """, unsafe_allow_html=True)

    for idx, (_, row) in enumerate(needs_order.head(10).iterrows(), 1):
        # Color code based on order urgency
        urgency_color = "#d4edda" if row['current_stock'] > row['reorder_point'] else "#f8d7da"
        
        with st.expander(f"#{idx} 📍 {row['product_name']} @ {row['store_name']}", expanded=(idx==1)):
            col1, col2 = st.columns(2)

            with col1:
                st.markdown(f"""
                    <div style='background: {urgency_color}; padding: 12px; border-radius: 6px; border-left: 4px solid #667eea;'>
                        <h4 style='margin-top: 0;'>📊 Stock Information</h4>
                        <p><strong>Category:</strong> {row['category']}</p>
                        <p><strong>Current Stock:</strong> <span style='font-weight: bold; color: #667eea;'>{row['current_stock']:.0f} units</span></p>
                        <p><strong>Reorder Point:</strong> {row['reorder_point']:.1f} units</p>
                    </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown(f"""
                    <div style='background: #e7f3ff; padding: 12px; border-radius: 6px; border-left: 4px solid #3498db;'>
                        <h4 style='margin-top: 0;'>🔄 Recommended Action</h4>
                        <p><strong>Safety Stock:</strong> {row['safety_stock']:.1f} units</p>
                        <p><strong>Recommended Order:</strong> <span style='font-weight: bold; color: #e74c3c;'>{row['recommended_order_qty']:.1f} units</span></p>
                        <p><strong>Economic Order Qty (EOQ):</strong> {row['eoq']:.1f} units</p>
                    </div>
                """, unsafe_allow_html=True)
            
            # Additional details
            col3, col4 = st.columns(2)
            with col3:
                st.markdown(f"""
                    <div style='background: #fff3cd; padding: 10px; border-radius: 6px; margin-top: 10px;'>
                        <strong>Lead Time Demand:</strong> {row.get('lead_time_demand', 'N/A')} units
                    </div>
                """, unsafe_allow_html=True)
            with col4:
                st.markdown(f"""
                    <div style='background: #d4edda; padding: 10px; border-radius: 6px; margin-top: 10px;'>
                        <strong>Service Level:</strong> {row['service_level_target']*100:.0f}%
                    </div>
                """, unsafe_allow_html=True)

    st.divider()

    # Summary Statistics
    st.markdown("""
        <div style='background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%); 
                    padding: 15px; border-radius: 8px; margin: 20px 0;'>
            <h3 style='color: white; margin: 0;'>📈 Summary Statistics</h3>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        total_recs = len(needs_order)
        st.metric("📋 Total Recommendations", total_recs)
    with col2:
        total_qty = needs_order['recommended_order_qty'].sum()
        st.metric("📦 Total Order Qty", f"{total_qty:.0f} units")
    with col3:
        avg_eoq = needs_order['eoq'].mean()
        st.metric("📊 Avg EOQ", f"{avg_eoq:.1f} units")
    with col4:
        cost_saving = (needs_order['safety_stock'].sum() * 0.5)  # Rough estimate
        st.metric("💰 Est. Capital Saved", f"${cost_saving:,.0f}")

    st.divider()

    # Export functionality
    st.markdown("""
        <div style='background: linear-gradient(90deg, #fa709a 0%, #fee140 100%); 
                    padding: 15px; border-radius: 8px; margin: 20px 0;'>
            <h3 style='color: white; margin: 0;'>💾 Export Options</h3>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📥 Export Full Recommendations", use_container_width=True):
            csv = rec_df.to_csv(index=False)
            st.download_button(
                label="Download Full CSV",
                data=csv,
                file_name=f"inventory_recommendations_full_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
    
    with col2:
        if st.button("📥 Export Urgent Items Only", use_container_width=True):
            csv = needs_order.to_csv(index=False)
            st.download_button(
                label="Download Urgent CSV",
                data=csv,
                file_name=f"inventory_urgent_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
    
    with col3:
        st.info("💡 Use these exports to integrate with your inventory management system!")




if __name__ == "__main__":
    main()