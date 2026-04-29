from core.db import get_connection

def monthly_report(month, year):
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT emp_id, pay_month, pay_year, gross, deductions, net
            FROM payroll
            WHERE pay_month = :1 AND pay_year = :2
            ORDER BY emp_id
        """, (month, year))

        rows = cur.fetchall()

        if not rows:
            print("No records found.")
            return

        for r in rows:
            print(f"Emp:{r[0]} | Month:{r[1]} | Year:{r[2]} | Net:{r[5]}")

    finally:
        cur.close()
        conn.close()


def salary_slip(emp_id, month, year):
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT emp_id, pay_month, pay_year, gross, deductions, net
            FROM payroll
            WHERE emp_id = :1 AND pay_month = :2 AND pay_year = :3
        """, (emp_id, month, year))

        row = cur.fetchone()

        if not row:
            print("No salary record found.")
            return

        print(f"""
-------- SALARY SLIP --------
Employee ID : {row[0]}
Month       : {row[1]}
Year        : {row[2]}
Gross       : {row[3]}
Deductions  : {row[4]}
Net Salary  : {row[5]}
-----------------------------
""")

    finally:
        cur.close()
        conn.close()