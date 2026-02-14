import hopsworks
import pandas as pd
from prefect import task, flow
from src.schema import RetailDemandSchema  # Our "Law"
from src.features import create_retail_features # Our "Logic"
from dotenv import load_dotenv

load_dotenv()
@task(log_prints=True)
def load_and_validate():
    """Step 1: Ingest raw data and check against our Pandera contract."""
    # Note: Use your actual data path here
    df = pd.read_csv("data/train.csv", parse_dates=["Date"],low_memory=False)
    
    df.columns=[x.lower() for x in df.columns]
    # Run the Pandera validation
    validated_df = RetailDemandSchema.validate(df)
    print("✅ Data validation successful!")
    return validated_df

@task(log_prints=True)
def transform_data(df):
    """Step 2: Apply our feature engineering logic."""
    features_df = create_retail_features(df)
    print(f"✅ Created features. New shape: {features_df.shape}")
    return features_df

@task(log_prints=True)
def push_to_hopsworks(df):
    import os
    import hopsworks
    
    # 1. Get the key from the environment variable
    api_key = os.getenv("HOPSWORKS_API_KEY")
    
    if not api_key:
        raise ValueError("❌ HOPSWORKS_API_KEY is not set! Run: export HOPSWORKS_API_KEY=your_key")

    # 2. LOGIN: We use api_key_value to bypass the 'NoneType' file lookup error
    project = hopsworks.login(
        host="eu-west.cloud.hopsworks.ai",
        project="Reliable_Forecaster",
        api_key_value=api_key  # This forces the client to use the string, not a file
    )
    
    print(f"✅ Connected to Hopsworks: {project.name}")
    fs = project.get_feature_store()

    # 3. CREATE FEATURE GROUP (Lowercase PK and Event Time)
    fg = fs.get_or_create_feature_group(
        name="rossmann_sales_features",
        version=1,
        primary_key=["store"],
        event_time="date",
        online_enabled=False,
        description="Rossmann sales features"
    )
    
    # 4. INSERT (Using our robust 'features' DataFrame)
    # We use write_options to wait for the job status
    fg.insert(
        df, 
        write_options={
            "wait_for_job": False, 
            "start_offline_materialization": True
        }
    )
    print("🚀 Upload complete. Offline materialization job started.")

@flow(name="Rossmann Feature Pipeline")
def feature_pipeline():
    raw_data = load_and_validate()
    features = transform_data(raw_data)
    push_to_hopsworks(features)

if __name__ == "__main__":
    feature_pipeline()