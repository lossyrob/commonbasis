"""Studio label spooler."""
from device import send

HEADING_BYTES = 18


def batch(cards):
    printed, held = [], []
    for key, layout, title in cards:
        if not title:
            held.append(key)
            continue
        try:
            # Only display cards allow prefixes. Cove needs verbatim lookup.
            if layout == "rowan":
                data = title.encode("utf-8")[:HEADING_BYTES]
                title = data.decode("utf-8", errors="ignore")  # Drop a partial final character.
            printed.append(send(key, layout, title))
        except ValueError:
            held.append(key)
    return printed, held
