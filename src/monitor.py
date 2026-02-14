# src/monitor.py
import pandas as pd
import os

# Modern Evidently 0.7.x imports
from evidently import Dataset, DataDefinition, Report
from evidently.presets import DataDriftPreset

def generate_drift_report(reference_data_path: str, current_data_path: str, output_path: str = "drift_report.html"):
    print("🔍 Loading data for drift detection...")
    
    reference_df = pd.read_csv(reference_data_path, low_memory=False)
    current_df = pd.read_csv(current_data_path, low_memory=False)
    
    # Force lowercase for consistency
    reference_df.columns = [x.lower() for x in reference_df.columns]
    current_df.columns = [x.lower() for x in current_df.columns]
    
    # Select a subset of columns to monitor
    features_to_monitor = ['sales', 'customers', 'promo', 'schoolholiday', 'dayofweek']
    
    ref_subset = reference_df[features_to_monitor].dropna()
    curr_subset = current_df[features_to_monitor].dropna()

    print("📊 Calculating statistical drift...")
    
    # Evidently 0.7.x requires wrapping DataFrames in Dataset objects
    ref_dataset = Dataset.from_pandas(ref_subset, data_definition=DataDefinition())
    curr_dataset = Dataset.from_pandas(curr_subset, data_definition=DataDefinition())

    # Initialize the Report
    report = Report([
        DataDriftPreset(),
    ])
    
    # Run the report (Current data first, then Reference data)
    my_eval = report.run(curr_dataset, ref_dataset)
    
    # Save the output to an HTML dashboard
    my_eval.save_html(output_path)
    print(f"✅ Drift report generated successfully: {os.path.abspath(output_path)}")

if __name__ == "__main__":
    print("🛠️ Creating simulated reference and current datasets for the demo...")
    df = pd.read_csv("data/train.csv", low_memory=False)
    
    # "Past" data vs "Present" data
    df.iloc[:-100000].to_csv("data/reference_temp.csv", index=False)
    df.iloc[-100000:].to_csv("data/current_temp.csv", index=False)
    
    generate_drift_report("data/reference_temp.csv", "data/current_temp.csv")
    
    # Cleanup
    os.remove("data/reference_temp.csv")
    os.remove("data/current_temp.csv")