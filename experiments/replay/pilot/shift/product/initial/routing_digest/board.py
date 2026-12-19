import csv


def write_board(manifest, path):
    cartons = manifest.groupby("lane")["cartons"].sum().compute().sort_index()
    with path.open("w", newline="", encoding="utf-8") as stream:
        out = csv.writer(stream)
        out.writerow(("lane", "cartons"))
        out.writerows((lane, int(count)) for lane, count in cartons.items())
