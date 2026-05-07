

from sklearn.model_selection import train_test_split
import pandas as pd
from src.config import FEATURES, TARGET

# Calculate duration and keep trips in a practical 1 to 60 minute range.
def calculate_trip_duration_in_minutes(data: pd.DataFrame, features: list = FEATURES, target: str = TARGET) -> pd.DataFrame:
    data = data.copy()
    data["duration"] = (
        data["lpep_dropoff_datetime"] - data["lpep_pickup_datetime"]
    ).dt.total_seconds() / 60
    data = data[(data["duration"] >= 1) & (data["duration"] <= 60)]
    data = data[(data["passenger_count"] > 0) & (data["passenger_count"] < 8)]
    data = data[features + [target]]
    return data

def train_test_split_data(data: pd.DataFrame):
    y = data["duration"]
    X = data.drop(columns=["duration"])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, random_state=42, test_size=0.2
    )
    return X_train, X_test, y_train, y_test