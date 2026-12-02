"""Train a small regression model, log it to MLflow, register it and point 'staging' at it.
Status: not run (mlflow and scikit-learn not installed here). API names from memory of MLflow 2.x.

  MLFLOW_TRACKING_URI=http://localhost:5000 python3 train.py --alpha 0.5
"""

import argparse

import mlflow
import mlflow.sklearn
from mlflow.tracking import MlflowClient
from sklearn.datasets import make_regression
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split

MODEL = "demo-model"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alpha", type=float, default=1.0)
    ap.add_argument("--noise", type=float, default=10.0)
    args = ap.parse_args()

    X, y = make_regression(n_samples=2000, n_features=8, noise=args.noise, random_state=0)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)

    mlflow.set_experiment("demo")
    with mlflow.start_run() as run:
        model = Ridge(alpha=args.alpha).fit(X_train, y_train)
        rmse = mean_squared_error(y_test, model.predict(X_test)) ** 0.5
        mlflow.log_params({"alpha": args.alpha, "noise": args.noise})
        mlflow.log_metric("rmse", rmse)
        info = mlflow.sklearn.log_model(model, "model", registered_model_name=MODEL, input_example=X_test[:2])
        print(f"run {run.info.run_id} rmse={rmse:.3f}")

    version = MlflowClient().get_latest_versions(MODEL)[-1].version  # deprecated in newer MLflow (not checked)
    MlflowClient().set_registered_model_alias(MODEL, "staging", version)
    print(f"{MODEL} version {version} is now @staging ({info.model_uri})")


if __name__ == "__main__":
    main()
