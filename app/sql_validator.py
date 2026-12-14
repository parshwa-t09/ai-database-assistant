import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError


ALLOWED_SCHEMA = {
    "customers": {
        "customer_id", "name", "city", "created_at"
    },
    "products": {
        "product_id", "product_name",
        "category", "price", "stock"
    },
    "orders": {
        "order_id", "customer_id",
        "order_date", "status"
    },
    "order_items": {
        "order_item_id", "order_id",
        "product_id", "quantity", "unit_price"
    }
}


ALLOWED_NODES = {
    "Select", "From", "Table", "TableAlias",
    "Identifier", "Column", "Alias", "Literal",
    "Where", "Join", "Group", "Having",
    "Order", "Ordered", "Limit", "Offset",
    "EQ", "NEQ", "GT", "GTE", "LT", "LTE",
    "And", "Or", "Not", "In", "Between",
    "Is", "Null", "Boolean", "Paren",
    "Like", "ILike", "Distinct", "Star",
    "Add", "Sub", "Mul", "Div",
    "Count", "Sum", "Avg", "Min", "Max",
    "Round", "Coalesce"
}


def validate_sql(sql: str):

    if not sql.strip():
        return False, "SQL query cannot be empty."

    try:
        statements = sqlglot.parse(
            sql, read="postgres"
        )

        if len(statements) != 1:
            return False, "Only one statement is allowed."

        statement = statements[0]

        if not isinstance(statement, exp.Select):
            return False, "Only SELECT queries are allowed."

        # 1. Validate SQL expressions and functions
        for node in statement.walk():

            node_type = type(node).__name__

            if node_type not in ALLOWED_NODES:
                return False, (
                    f"Unsupported SQL operation: {node_type}"
                )

        # 2. Validate tables and aliases
        tables = list(statement.find_all(exp.Table))

        if not tables:
            return False, "An approved table is required."

        table_aliases = {}

        for table in tables:

            if table.catalog or table.db not in ("", "public"):
                return False, "Unauthorized database schema."

            if table.name not in ALLOWED_SCHEMA:
                return False, f"Unauthorized table: {table.name}"

            alias = table.args.get("alias")

            if alias and alias.args.get("columns"):
                return False, "Column alias lists are unsupported."

            if table.alias_or_name in table_aliases:
                return False, "Duplicate table alias."

            table_aliases[table.alias_or_name] = table.name

        # 3. Restrict wildcard access
        for star in statement.find_all(exp.Star):

            if not isinstance(star.parent, exp.Count):
                return False, "SELECT * is not allowed."

        # 4. Validate individual columns
        output_aliases = {
            item.alias
            for item in statement.expressions
            if isinstance(item, exp.Alias)
        }

        for column in statement.find_all(exp.Column):

            if column.catalog or column.db:
                return False, "Unsupported column qualifier."

            if column.table:

                table_name = table_aliases.get(column.table)

                if not table_name:
                    return False, "Unknown table alias."

                if column.name not in ALLOWED_SCHEMA[table_name]:
                    return False, (
                        f"Unauthorized column: {column.name}"
                    )

            else:

                if (
                    isinstance(column.parent, exp.Ordered)
                    and column.name in output_aliases
                ):
                    continue

                matches = [
                    table_name
                    for table_name in table_aliases.values()
                    if column.name in ALLOWED_SCHEMA[table_name]
                ]

                if len(matches) != 1:
                    return False, (
                        f"Unknown, restricted or ambiguous "
                        f"column: {column.name}"
                    )

        return True, "SQL allowlist validation passed."

    except ParseError:
        return False, "Invalid SQL syntax."


if __name__ == "__main__":

    sql = input("Enter SQL query: ")

    is_valid, message = validate_sql(sql)

    print("Valid:", is_valid)
    print("Message:", message)