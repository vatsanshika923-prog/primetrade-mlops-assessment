# import pandas as pd
# import yaml

# print("Program Started")

# # Load Config
# with open("config.yaml", "r") as file:
#     config = yaml.safe_load(file)

# required_fields = ["seed", "window", "version"]

# for field in required_fields:
#     if field not in config:
#         raise ValueError(f"Missing config field: {field}")

# print("Config Validated Successfully")
# print(config)

# # Load Dataset
# import pandas as pd

# df = pd.read_csv("data.csv", header=None)

# # Split the single column into multiple columns
# df = df[0].str.split(",", expand=True)

# # First row becomes header
# df.columns = df.iloc[0]

# # Remove header row from data
# df = df[1:].reset_index(drop=True)

# print(df.columns)
# df["close"] = pd.to_numeric(df["close"])

# print(df["close"].head())
# window = 5

# df["rolling_mean"] = df["close"].rolling(window=window).mean()

# df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)

# print(df[["close", "rolling_mean", "signal"]].head(10))\


import argparse
import json
import logging
import time
import numpy as np
import pandas as pd
import yaml


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    return parser.parse_args()


def setup_logger(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )


def load_config(config_path):
    with open(config_path, "r") as file:
        config = yaml.safe_load(file)

    required_fields = ["seed", "window", "version"]

    for field in required_fields:
        if field not in config:
            raise ValueError(f"Missing config field: {field}")

    return config


def load_dataset(path):
    # Handle your quoted CSV format
    df = pd.read_csv(path, header=None)

    if df.empty:
        raise ValueError("Dataset is empty")

    df = df[0].str.split(",", expand=True)

    df.columns = df.iloc[0]

    df = df[1:].reset_index(drop=True)

    if "close" not in df.columns:
        raise ValueError("Missing required column: close")

    df["close"] = pd.to_numeric(df["close"])

    return df


def generate_signals(df, window):
    logging.info("Calculating rolling mean")

    df["rolling_mean"] = (
        df["close"]
        .rolling(window=window)
        .mean()
    )

    logging.info("Generating signals")

    df["signal"] = (
        df["close"] > df["rolling_mean"]
    ).astype(int)

    return df


def write_success_metrics(
    output_path,
    version,
    rows_processed,
    signal_rate,
    latency_ms,
    seed
):
    result = {
        "version": version,
        "rows_processed": rows_processed,
        "metric": "signal_rate",
        "value": round(signal_rate, 4),
        "latency_ms": latency_ms,
        "seed": seed,
        "status": "success"
    }

    with open(output_path, "w") as file:
        json.dump(result, file, indent=2)

    return result


def write_error_metrics(
    output_path,
    version,
    error_message
):
    result = {
        "version": version,
        "status": "error",
        "error_message": error_message
    }

    with open(output_path, "w") as file:
        json.dump(result, file, indent=2)


def main():
    args = parse_args()

    setup_logger(args.log_file)

    start_time = time.time()

    version = "v1"

    try:
        logging.info("Job Started")

        config = load_config(args.config)

        version = config["version"]

        logging.info(
            f"Config loaded | seed={config['seed']} "
            f"window={config['window']} "
            f"version={config['version']}"
        )

        np.random.seed(config["seed"])

        df = load_dataset(args.input)

        logging.info(
            f"Rows loaded: {len(df)}"
        )

        df = generate_signals(
            df,
            config["window"]
        )

        rows_processed = len(df)

        signal_rate = df["signal"].mean()

        latency_ms = int(
            (time.time() - start_time) * 1000
        )

        result = write_success_metrics(
            args.output,
            config["version"],
            rows_processed,
            signal_rate,
            latency_ms,
            config["seed"]
        )

        logging.info(f"Metrics: {result}")
        logging.info("Job Completed Successfully")

        print(
            json.dumps(
                result,
                indent=2
            )
        )

    except Exception as e:
        logging.exception("Job Failed")

        write_error_metrics(
            args.output,
            version,
            str(e)
        )

        print(
            json.dumps(
                {
                    "version": version,
                    "status": "error",
                    "error_message": str(e)
                },
                indent=2
            )
        )

        raise


if __name__ == "__main__":
    main()