
import os

from dotenv import load_dotenv

import mlflow
from mlflow import MlflowClient
from argparse import ArgumentParser
from sklearn.linear_model import LinearRegression
from sklearn.metrics import root_mean_squared_error

from src.data_loading import download_data, load_data
from src.preprocessing import calculate_trip_duration_in_minutes, train_test_split_data
from src.config import FEATURES, TARGET
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)

def main():
    # Set up argument parser for command-line execution
    parser = ArgumentParser(description="Train a linear regression model to predict taxi ride duration.")
    parser.add_argument("--year", type=int, default=2024, help="Year of the taxi data (default: 2024)")
    parser.add_argument("--month", type=int, default=1, help="Month of the taxi data (default: 1)")
    parser.add_argument("--color", type=str, default="green", help="Color of the taxi data (default: green)")
    args = parser.parse_args()

    # Load environmental variables
    load_dotenv()

    # Set up MLflow client and experiment
    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI"))
    mlflow.set_experiment(os.getenv("MLFLOW_EXPERIMENT_NAME"))
    
    # Download the data
    download_data(year = args.year, month = args.month, color = args.color)

    # Load the data into a Dataframe
    df = load_data(year = args.year, month = args.month, color = args.color)

    # Feature engineering and data preprocessing
    df = calculate_trip_duration_in_minutes(df)
    X_train, X_test, y_train, y_test = train_test_split_data(df)

    # Train the model and start an MLflow run
    with mlflow.start_run():
        tags = {
            "model": "linear regression",
            "developer": "Kevin",
            "dataset": f"{args.color}-taxi",
            "year": args.year,
            "month": args.month,
            "features": FEATURES,
            "target": TARGET,
        }
        mlflow.set_tags(tags)

        lr = LinearRegression()
        lr.fit(X_train, y_train)

        y_pred = lr.predict(X_test)
        rmse = root_mean_squared_error(y_test, y_pred)
        mlflow.log_metric("rmse", rmse)
        model_info = mlflow.sklearn.log_model(
            sk_model=lr,
            name="mlflow-model",
            serialization_format="skops"
            )
        active_run = mlflow.active_run()
        assert active_run is not None
        run_id = active_run.info.run_id

        client = MlflowClient()
        model_name = "green-taxi-ride-duration"

        try:
            client.create_registered_model(
                name=model_name,
                tags={"framework": "scikit-learn"},
                description="Model to predict ride duration in NYC",
            )
        except Exception:
            print(f"Registered model {model_name} already exists. Reusing it.")

        mv = client.create_model_version(
            name=model_name,
            source=model_info.model_uri,
            run_id=run_id,
        )

        client.set_registered_model_alias(
            name=model_name,
            version=mv.version,
            alias="production",
        )

if __name__ == "__main__":
    main()