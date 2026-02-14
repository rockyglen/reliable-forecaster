import pandas as pd
import numpy as np

def create_retail_features(df: pd.DataFrame) -> pd.DataFrame:
    # 1. Force lowercase columns immediately
    df.columns = [x.lower() for x in df.columns]

    # 2. Fix the date and sort
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values(['store', 'date']).reset_index(drop=True)

    # 3. Clean Categorical Types (The #1 reason for 7s failures)
    if 'stateholiday' in df.columns:
        # Replace 0 with 'no', 1 with 'yes', and ensure everything is a clean string
        df['stateholiday'] = df['stateholiday'].astype(str).str.strip().str.lower()
        df['stateholiday'] = df['stateholiday'].replace(['0', '0.0', 'nan', 'none'], 'no_holiday')
    
    # 4. Feature Engineering
    df['month'] = df['date'].dt.month.astype(int)
    df['day_of_month'] = df['date'].dt.day.astype(int)
    df['week_of_year'] = df['date'].dt.isocalendar().week.astype(int)

    # Historical Lags
    df['sales_lag_1'] = df.groupby('store')['sales'].shift(1)
    df['sales_lag_7'] = df.groupby('store')['sales'].shift(7)

    # Moving Average Trend
    df['sales_moving_avg_7'] = df.groupby('store')['sales'].transform(
        lambda x: x.rolling(window=7).mean()
    )

    # 🛑 THE SPARK SAFETY LAYER
    # 1. Remove duplicates (Spark Materialization hates non-unique store/date pairs)
    df = df.drop_duplicates(subset=['store', 'date'])
    
    # 2. Clean NaNs and Infinity
    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.dropna().copy()
    
    # 3. Downcast to float32 (More stable for Spark/Hudi)
    float_cols = df.select_dtypes(include=['float64']).columns
    df[float_cols] = df[float_cols].astype('float32')

    return df