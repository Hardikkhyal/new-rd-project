from core.db import get_connection

def monthly_report(month, year):
    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT emp_id, pay_month, pay_year, gross, deductions, net
            FROM payroll
            WHERE pay_month = :1 AND pay_year = :2
            ORDER BY emp_id
        """, (month, year))

        rows = cur.fetchall()

        if not rows:
            print("No records found.")
            return []

        for r in rows:
            print(f"Emp:{r[0]} | Month:{r[1]} | Year:{r[2]} | Net:{r[5]}")
        return rows

    except Exception as e:
        print(f"Database Error: {e}")
        raise

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


def salary_slip(emp_id, month, year):
    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT emp_id, pay_month, pay_year, gross, deductions, net
            FROM payroll
            WHERE emp_id = :1 AND pay_month = :2 AND pay_year = :3
        """, (emp_id, month, year))

        row = cur.fetchone()

        if not row:
            print("No salary record found.")
            return None

        return row

    except Exception as e:
        print(f"Database Error: {e}")
        raise

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()