from cafetlu.db import get_connection

def list_menu_items():
    q = """select
            m.code,
            m.name,
            c.name category_name,
            m.price_vnd
        from menu_items m
        join menu_categories c on c.code = m.category_code
        order by m.code
        """

    with get_connection() as conn:
        with conn.cursor(dictionary=True) as cursor:
            cursor.execute(q)
            return cursor.fetchall()
