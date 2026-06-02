# MLOps Technical Assessment

## Overview

This project implements a simple MLOps-style batch processing pipeline in Python.

Features:

* YAML-based configuration
* Dataset validation
* Rolling mean computation
* Binary signal generation
* Structured metrics output
* Logging
* Dockerized execution

## Local Execution

Install dependencies:

pip install -r requirements.txt

Run:

python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log

## Output

The program generates:

* metrics.json
* run.log

Example metrics output:

{
"version": "v1",
"rows_processed": 10000,
"metric": "signal_rate",
"value": 0.4989,
"latency_ms": 210,
"seed": 42,
"status": "success"
}

## Docker

Build:

docker build -t mlops-task .

Run:

docker run --rm mlops-task
