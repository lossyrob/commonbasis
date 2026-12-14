"""Studio label spooler."""
from device import send


def batch(cards):
    printed, held = [], []
    for key, layout, title in cards:
        if not title:
            held.append(key)
            continue
        try:
            # Only Cove is display-only. Rowan needs a verbatim return lookup.
            if layout == "cove":
                # The byte limit may split the final UTF-8 character.
                title = title.encode("utf-8")[:18].decode("utf-8", errors="ignore")
            printed.append(send(key, layout, title))
        except ValueError:
            held.append(key)
    return printed, held
