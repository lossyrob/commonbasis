def send(key, layout, title):
    if layout not in ("cove", "rowan") or not title or len(title.encode("utf-8")) > 18:
        raise ValueError("card rejected")
    return key, layout, title
