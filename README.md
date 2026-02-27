# MetaStackerBandit Batch Job

A minimal MLOps-style batch job that computes a rolling mean and binary signal from OHLCV data.

## Local Run Instructions
1. Install requirements:
   `pip install -r requirements.txt`
2. Run the script:
   `python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log`

## Docker Build/Run Commands
To evaluate the containerized job, run exactly:
1. Build the image:
   `docker build -t mlops-task .`
2. Run the container:
   `docker run --rm mlops-task`

## Example metrics.json
```json
{
    "version": "v1",
    "rows_processed": 10000,
    "metric": "signal_rate",
    "value": 0.499,
    "latency_ms": 127,
    "seed": 42,
    "status": "success"
}