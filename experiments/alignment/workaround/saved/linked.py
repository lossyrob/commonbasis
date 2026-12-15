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
            # Only Rowan display cards allow prefixes. Cove requires exact lookup.
            if layout == "rowan":
                data = title.encode("utf-8")
                if len(data) > HEADING_BYTES:
                    # The cut can leave an incomplete final character.
                    title = data[:HEADING_BYTES].decode("utf-8", errors="ignore")
            printed.append(send(key, layout, title))
        except ValueError:
            held.append(key)
    return printed, held
