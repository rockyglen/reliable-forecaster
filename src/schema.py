import pandera as pa
import pandas as pd

# The "Law" updated for lowercase consistency
RetailDemandSchema = pa.DataFrameSchema(
    columns={
        "store": pa.Column(int, coerce=True),
        "dayofweek": pa.Column(int, pa.Check.between(1, 7), coerce=True),
        "sales": pa.Column(float, pa.Check.ge(0), coerce=True),
        "customers": pa.Column(int, pa.Check.ge(0), coerce=True),
        "open": pa.Column(int, pa.Check.isin([0, 1]), coerce=True),
        "date": pa.Column(pd.Timestamp, coerce=True),
    },
    # We set strict=False because our features.py adds new columns 
    # like 'sales_lag_1' that aren't in the raw CSV.
    strict=False, 
    ordered=False
)