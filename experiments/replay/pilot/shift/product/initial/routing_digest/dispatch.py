def dispatch_summary(manifest):
    scans = manifest.groupby("lane", observed=True).size().compute().sort_index()
    return {"active_lanes": [{"lane": lane, "scans": int(count)} for lane, count in scans.items()]}
