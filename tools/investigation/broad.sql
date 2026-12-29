-- Earlier assumption for comparison only. Transfer either scanner timing.
SELECT *, '--work' AS requested FROM runs
UNION ALL
SELECT *, '--proposal' AS requested FROM runs
