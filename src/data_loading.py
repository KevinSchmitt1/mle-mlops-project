

# Download the data
from pathlib import Path
import pandas as pd
from urllib.request import urlretrieve




def download_data(year: int = 2024, month: int = 1, color: str = "green"):
    data_path = Path(f"./data/raw/{color}_tripdata_{year}-{month:02d}.parquet")
    data_path.parent.mkdir(exist_ok=True)
    if not data_path.exists():
        urlretrieve(
            f"https://d37ci6vzurychx.cloudfront.net/trip-data/{color}_tripdata_{year}-{month:02d}.parquet",
        data_path,
    )
        
def load_data(year: int = 2024, month: int = 1, color: str = "green") -> pd.DataFrame:
    data_path = Path(f"./data/raw/{color}_tripdata_{year}-{month:02d}.parquet")
    if not data_path.exists():
        raise FileNotFoundError(f"Data file {data_path} not found. Please check if the file exists or run download_data() first.")
    return pd.read_parquet(data_path)