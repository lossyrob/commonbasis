"""Check the version-sensitive behavior outside either application."""
import dask
import dask.dataframe as dd
import pandas as pd


df = pd.DataFrame({"lane": pd.Categorical(["a", "a"], categories=["a", "b"]), "n": [0, 2]})
manifest = dd.from_pandas(df, npartitions=2)
print(pd.__version__, dask.__version__)
for arguments in [{}, {"observed": False}, {"observed": True}]:
    counts = manifest.groupby("lane", **arguments)["n"].sum().compute()
    print(arguments, counts.to_dict())
print(pd.to_datetime(pd.Series(["2025-10-08T09:05:00Z"]), utc=True).astype("int64").max())
