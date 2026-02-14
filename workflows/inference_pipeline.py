import os
import joblib
import hopsworks
import pandas as pd
from prefect import task, flow
from dotenv import load_dotenv

load_dotenv()

@task(log_prints=True)
def download_model():
    print("☁️ Connecting to Hopsworks Model Registry...")
    project = hopsworks.login(
        host="eu-west.cloud.hopsworks.ai",
        project="Reliable_Forecaster",
        api_key_value=os.getenv("HOPSWORKS_API_KEY")
    )
    mr = project.get_model_registry()
    
    print("📥 Downloading 'rossmann_sales_model' version 1...")
    # Fetch the exact model version we just trained
    model_meta = mr.get_model("rossmann_sales_model", version=1)
    model_dir = model_meta.download()
    
    print("🧠 Loading LightGBM model into memory...")
    model = joblib.load(model_dir + "/lightgbm_model.pkl")
    return model, project

@task(log_prints=True)
def fetch_latest_batch_data(project):
    fs = project.get_feature_store()
    fg = fs.get_feature_group(name="rossmann_sales_features", version=1)
    
    print("📥 Pulling data from the OFFLINE store for batch inference...")
    df = fg.read()
    
    # Sort to find the absolute most recent date we have data for
    df = df.sort_values("date")
    latest_date = df['date'].max()
    print(f"📅 Latest available date in features: {latest_date}")
    
    # Filter for ONLY the latest day to predict the *next* day for all stores
    batch_df = df[df['date'] == latest_date].copy()
    
    print(f"✅ Grabbed latest features for {len(batch_df)} stores.")
    return batch_df

@task(log_prints=True)
def generate_predictions(model, batch_df):
    # Apply the exact same preprocessing we did in training
    batch_df['stateholiday'] = batch_df['stateholiday'].astype(str).map({'0': 0, 'a': 1, 'b': 2, 'c': 3})
    batch_df['stateholiday'] = batch_df['stateholiday'].fillna(0).astype(int)
    
    # Drop columns the model isn't allowed to see
    X_predict = batch_df.drop(columns=["sales", "date"], errors='ignore')
    
    print("🔮 Generating predictions for the next business day...")
    predictions = model.predict(X_predict)
    
    # Attach predictions back to the store IDs so we know which prediction belongs to who
    results = pd.DataFrame({
        'store': batch_df['store'],
        'forecasted_sales': predictions.round(2) # Rounding to actual currency format
    })
    
    print("\n📈 Sample Predictions for Tomorrow:")
    print(results.head(10).to_string(index=False))
    
    return results

@flow(name="Rossmann Batch Inference Pipeline")
def batch_inference_pipeline():
    model, project = download_model()
    batch_data = fetch_latest_batch_data(project)
    generate_predictions(model, batch_data)

if __name__ == "__main__":
    batch_inference_pipeline()