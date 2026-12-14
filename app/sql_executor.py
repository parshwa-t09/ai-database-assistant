import json

import psycopg
import sqlglot
from sqlglot import exp
from psycopg_pool import PoolTimeout

from app.connection_pool import pool
from app.sql_validator import validate_sql


MAX_ROWS = 100


def execute_sql(sql: str):

    is_valid, message = validate_sql(sql)

    if not is_valid:
        return {
            "status": "rejected",
            "message": message
        }

    statement = sqlglot.parse_one(
        sql, read="postgres"
    )

    # Enforce approved schema
    for table in statement.find_all(exp.Table):
        table.set("db", exp.to_identifier("public"))

    # Enforce maximum result size
    limit = statement.args.get("limit")

    if limit is None:
        statement = statement.limit(MAX_ROWS + 1)

    else:
        value = limit.expression

        if not isinstance(value, exp.Literal) or not value.is_int:
            return {
                "status": "rejected",
                "message": "LIMIT must be an integer."
            }

        statement = statement.limit(
            min(int(value.this), MAX_ROWS + 1)
        )

    safe_sql = statement.sql(dialect="postgres")

    is_valid, message = validate_sql(safe_sql)

    if not is_valid:
        return {
            "status": "rejected",
            "message": message
        }

    try:

        with pool.connection() as conn:
            with conn.transaction():
                with conn.cursor() as cursor:

                    cursor.execute(
                        "SET TRANSACTION READ ONLY"
                    )

                    cursor.execute(
                        "SET LOCAL statement_timeout = '5s'"
                    )

                    cursor.execute(
                        "SET LOCAL lock_timeout = '2s'"
                    )

                    cursor.execute(
                        "SET LOCAL search_path = pg_catalog, public, pg_temp"
                    )

                    cursor.execute("SELECT current_user")

                    if cursor.fetchone()[0] != "ai_reader":
                        return {
                            "status": "rejected",
                            "message": "Unauthorized database user."
                        }

                    cursor.execute(safe_sql, prepare=True)

                    columns = [
                        column.name
                        for column in cursor.description
                    ]

                    rows = cursor.fetchmany(MAX_ROWS + 1)

                    truncated = len(rows) > MAX_ROWS

                    rows = rows[:MAX_ROWS]

                    return {
                        "status": "success",
                        "columns": columns,
                        "rows": rows,
                        "row_count": len(rows),
                        "truncated": truncated
                    }

    except psycopg.errors.QueryCanceled:
        return {
            "status": "error",
            "message": "Query execution timed out."
        }

    except PoolTimeout:
        return {
            "status": "error",
            "message": "Database connection unavailable."
        }

    except psycopg.Error:
        return {
            "status": "error",
            "message": "Database query execution failed."
        }


if __name__ == "__main__":

    try:
        pool.open(wait=True, timeout=10)

        sql = input("Enter SQL query: ")

        result = execute_sql(sql)

        print(json.dumps(
            result,
            indent=4,
            default=str
        ))

    finally:
        pool.close()