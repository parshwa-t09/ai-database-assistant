def generate_response(result: dict):

    columns = result["columns"]
    rows = result["rows"]

    if not rows:
        return "No matching records were found."

    if len(rows) == 1 and len(columns) == 1:
        value = rows[0][0]

        if value is None:
            return "No matching value was found."

        return f"{columns[0]}: {value}"

    lines = [
        f"Found {result['row_count']} records:"
    ]

    for index, row in enumerate(rows, start=1):

        details = ", ".join(
            f"{column}: {value}"
            for column, value in zip(columns, row)
        )

        lines.append(f"{index}. {details}")

    if result["truncated"]:
        lines.append(
            "Results are limited to 100 records."
        )

    return "\n".join(lines)
