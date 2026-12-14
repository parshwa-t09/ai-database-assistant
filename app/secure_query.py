from app.database import get_connection


def get_customers_by_city(city):

    with get_connection() as conn:
        with conn.cursor() as cursor:

            query = """
                SELECT customer_id, name, city
                FROM customers
                WHERE city = %s
                ORDER BY customer_id;
            """

            cursor.execute(query, (city,))

            return cursor.fetchall()


if __name__ == "__main__":

    city = input("Enter customer city: ").strip()

    customers = get_customers_by_city(city)

    if customers:
        for customer in customers:
            print(customer)
    else:
        print("No customers found.")