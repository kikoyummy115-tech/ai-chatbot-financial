def parse_money(value):

    if value is None:
        raise ValueError("A value is required.")

    cleaned = (
        str(value)
        .replace(",", "")
        .replace("$", "")
        .replace("USD", "")
        .replace("KG", "")
        .strip()
    )

    amount = float(cleaned)

    if amount < 0:
        raise ValueError("Value cannot be negative.")

    return amount