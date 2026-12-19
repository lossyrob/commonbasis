import pandas as pd


def run_info(manifest):
    scan_times = pd.to_datetime(manifest["scan_time"].compute(), utc=True)
    return {"last_scan_ns": int(scan_times.astype("int64").max())}
