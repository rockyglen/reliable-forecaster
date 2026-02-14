import os
import joblib
import hopsworks
import pandas as pd
import lightgbm as lgb
from prefect import task, flow
from dotenv import load_dotenv

load_dotenv()

@task(log_prints=True)
def fetch_data():
    project = hopsworks.login(
        host="eu-west.cloud.hopsworks.ai",
        project="Reliable_Forecaster",
        api_key_value=os.getenv("HOPSWORKS_API_KEY")
    )
    fs = project.get_feature_store()
    fg = fs.get_feature_group(name="rossmann_sales_features", version=1)
    
    print("📥 Pulling raw data directly from the Feature Group...")
    df = fg.read()
    
    print(f"✅ Success! Data shape: {df.shape}")
    return df

@task(log_prints=True)
def train_model(df):
    if 'sales' not in df.columns:
        raise ValueError("❌ The 'sales' column is missing!")

    df = df.sort_values("date")
    
    # Map stateholiday to integers
    df['stateholiday'] = df['stateholiday'].astype(str).map({'0': 0, 'a': 1, 'b': 2, 'c': 3})
    df['stateholiday'] = df['stateholiday'].fillna(0).astype(int)

    train_df = df.iloc[:-45000]
    test_df = df.iloc[-45000:]
    
    X_train = train_df.drop(columns=["sales", "date"], errors='ignore')
    y_train = train_df["sales"]
    X_test = test_df.drop(columns=["sales", "date"], errors='ignore')
    y_test = test_df["sales"]
    
    print(f"🚀 Training LightGBM on {len(X_train)} rows...")
    model = lgb.LGBMRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    score = model.score(X_test, y_test)
    print(f"🎯 Model R2 Score: {score:.4f}")
    
    # Return BOTH the model and the score now!
    return model, score

@task(log_prints=True)
def save_model_to_registry(model, score):
    print("💾 Saving model locally...")
    model_dir = "rossmann_model"
    if not os.path.exists(model_dir):
        os.makedirs(model_dir)
    
    # Save the LightGBM model as a .pkl file
    joblib.dump(model, model_dir + "/lightgbm_model.pkl")
    
    print("☁️ Uploading to Hopsworks Model Registry...")
    project = hopsworks.login(
        host="eu-west.cloud.hopsworks.ai",
        project="Reliable_Forecaster",
        api_key_value=os.getenv("HOPSWORKS_API_KEY")
    )
    mr = project.get_model_registry()
    
    # Create the model metadata in Hopsworks
    rossmann_model = mr.python.create_model(
        name="rossmann_sales_model",
        metrics={"R2_score": score},
        description="LightGBM model to predict daily Rossmann store sales."
    )
    
    # Upload the directory containing our .pkl file
    rossmann_model.save(model_dir)
    print("✅ Model successfully registered in Hopsworks!")

@flow(name="Rossmann Training Pipeline")
def training_pipeline():
    df = fetch_data()
    model, score = train_model(df)
    save_model_to_registry(model, score)

if __name__ == "__main__":
    training_pipeline()