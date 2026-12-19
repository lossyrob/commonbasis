# RT-18 Floor display rollout

2025-08-21 · Accepted by North Terminal Operations

Keep the three lane rows in the same positions on the wall during the whole shift. For the CSV feed, send one row per configured lane in floor order. An idle lane must carry a numeric zero. The display rejects a partial layout and continues to show the previous shift until a complete snapshot arrives.

We tested the snapshot with the staging wall reader. Route Ops can own the category list alongside the scanner setup. Operations will update the floor layout with Route Ops if the terminal adds a lane.
