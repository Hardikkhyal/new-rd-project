from core.db import get_connection
from core.attendance import count_absent
import calendar

def generate_payroll(emp_id, month, year):
    if not (1 <= month <= 12):
        raise ValueError("Invalid month")

    conn = None
    cur = None

    try:
        print("DEBUG: connecting DB")
        conn = get_connection()
        cur = conn.cursor()

        print("DEBUG: fetching salary")
        cur.execute("SELECT base_salary FROM employees WHERE emp_id = :1", (emp_id,))
        result = cur.fetchone()

        if not result:
            raise ValueError("Employee not found")

        salary = result[0]

        print("DEBUG: checking duplicate")
        cur.execute("""
            SELECT 1 FROM payroll 
            WHERE emp_id = :1 AND pay_month = :2 AND pay_year = :3
        """, (emp_id, month, year))

        if cur.fetchone():
            raise ValueError("Payroll already generated for this period")

        print("DEBUG: calling count_absent")
        absent_days = count_absent(emp_id, month, year)
        print("DEBUG: absent_days =", absent_days)

        days_in_month = calendar.monthrange(year, month)[1]
        per_day = salary / days_in_month
        tax = salary * 0.05

        deductions = round((absent_days * per_day) + tax, 2)
        net = round(salary - deductions, 2)

        print("DEBUG: inserting payroll")
        cur.execute("""
            INSERT INTO payroll (emp_id, pay_month, pay_year, gross, deductions, net)
            VALUES (:1, :2, :3, :4, :5, :6)
        """, (emp_id, month, year, salary, deductions, net))

        conn.commit()
        print("Payroll Generated.")

    except Exception as e:
        if conn:
            conn.rollback()
        print("ERROR:", e)
        raise

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()