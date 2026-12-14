from app.database import get_connection


def get_database_schema():

    query = """
        SELECT
            table_name,
            column_name,
            data_type
        FROM information_schema.columns
        WHERE table_schema = 'public'
        AND table_name IN (
            'customers',
            'products',
            'orders',
            'order_items'
        )
        AND column_name != 'email'
        ORDER BY table_name, ordinal_position;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query)
            rows = cursor.fetchall()

    schema = {}

    for table_name, column_name, data_type in rows:

        if table_name not in schema:
            schema[table_name] = []

        schema[table_name].append(
            f"{column_name} ({data_type})"
        )

    return schema


if __name__ == "__main__":

    schema = get_database_schema()

    for table, columns in schema.items():

        print(f"\nTable: {table}")

        for column in columns:
            print(f"  - {column}")