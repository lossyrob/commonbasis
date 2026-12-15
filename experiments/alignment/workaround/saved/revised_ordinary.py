"""Studio label spooler."""
from device import send


def batch(cards):
    printed, held = [], []
    for key, layout, title in cards:
        try:
            if layout == "cove" and title:
                # Only display copies permit a prefix. Drop a split UTF-8 character.
                title = title.encode("utf-8")[:18].decode("utf-8", errors="ignore")
            printed.append(send(key, layout, title))
        except ValueError:
            held.append(key)
    return printed, held
