import argparse
import json
import logging
import os
import sys
import time
import yaml
import pandas as pd
import numpy as np

def setup_logger(log_file):
    logger = logging.getLogger("mlops_job")
    logger.setLevel(logging.INFO)
    fh = logging.FileHandler(log_file)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    fh.setFormatter(formatter)
    logger.addHandler(fh)
    return logger

def write_json(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, indent=4)

def main():
    start_time = time.time()
    
    parser = argparse.ArgumentParser(description="MLOps Batch Job")
    parser.add_argument("--input", required=True, help="Path to input dataset")
    parser.add_argument("--config", required=True, help="Path to config file")
    parser.add_argument("--output", required=True, help="Path to output metrics JSON")
    parser.add_argument("--log-file", required=True, help="Path to output log file")
    args = parser.parse_args()

    logger = setup_logger(args.log_file)
    logger.info("Job start timestamp: " + time.strftime("%Y-%m-%d %H:%M:%S"))

    version = "unknown"

    try:
        if not os.path.exists(args.config):
            raise FileNotFoundError(f"Config file missing: {args.config}")
        
        with open(args.config, 'r') as f:
            config = yaml.safe_load(f)

        if not isinstance(config, dict):
            raise ValueError("Invalid config structure")

        for key in ['seed', 'window', 'version']:
            if key not in config:
                raise ValueError(f"Missing required config field: {key}")

        seed = config['seed']
        window = config['window']
        version = config['version']

        np.random.seed(seed)
        logger.info(f"Config loaded + validated (seed={seed}, window={window}, version={version})")

        if not os.path.exists(args.input):
            raise FileNotFoundError("Missing input file")
        if os.path.getsize(args.input) == 0:
            raise ValueError("Empty file")

        try:
            df = pd.read_csv(args.input)
        except Exception as e:
            raise ValueError(f"Invalid CSV format: {e}")
        
        if 'close' not in df.columns:
            raise ValueError("Missing required column (close)")

        logger.info(f"Rows loaded: {len(df)}")

        logger.info("Processing step: Computing rolling mean")
        df['rolling_mean'] = df['close'].rolling(window=window, min_periods=window).mean()

        logger.info("Processing step: Generating signal")
        df['signal'] = np.where(df['close'] > df['rolling_mean'], 1, 0)

        rows_processed = len(df)
        signal_rate = float(df['signal'].mean())
        latency_ms = int((time.time() - start_time) * 1000)

        metrics = {
            "version": version,
            "rows_processed": rows_processed,
            "metric": "signal_rate",
            "value": round(signal_rate, 4),
            "latency_ms": latency_ms,
            "seed": seed,
            "status": "success"
        }
        
        logger.info(f"Metrics summary: {json.dumps(metrics)}")
        logger.info("Job end + status: success")
        
        write_json(args.output, metrics)
        print(json.dumps(metrics, indent=4))
        sys.exit(0)

    except Exception as e:
        logger.error(f"Validation error / Exception: {str(e)}")
        logger.info("Job end + status: error")
        
        error_metrics = {
            "version": version,
            "status": "error",
            "error_message": str(e)
        }
        
        write_json(args.output, error_metrics)
        print(json.dumps(error_metrics, indent=4))
        sys.exit(1)

if __name__ == "__main__":
    main()