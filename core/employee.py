from core.db import get_connection
from tabulate import tabulate

VALID_STATUS = ["ACTIVE", "INACTIVE"]

def add_employee(emp_id, name, dept, desig, join_date, salary, status):
    conn = None
    cur = None

    try:
        status = status.strip().upper()

        if status not in VALID_STATUS:
            print("Invalid status. Use ACTIVE or INACTIVE.")
            return False

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO employees 
            (emp_id, name, dept, desig, join_date, base_salary, status)
            VALUES (:1, :2, :3, :4, :5, :6, :7)
        """, (emp_id, name, dept, desig, join_date, salary, status))

        conn.commit()
        print("Employee added successfully.")
        return True

    except Exception as e:
        if conn:
            conn.rollback()

        if "ORA-00001" in str(e):
            print("Employee ID already exists.")
        else:
            print(f"Database Error: {e}")
        raise

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


def list_employees():
    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT emp_id, name, dept, desig, join_date, base_salary, status 
            FROM employees 
            ORDER BY emp_id
        """)

        rows = cur.fetchall()

        if not rows:
            print("No employees found.")
            return

        table_data = []
        for r in rows:
            join_date_str = r[4].strftime('%Y-%m-%d') if hasattr(r[4], 'strftime') else str(r[4])
            salary_str = f"₹{r[5]:,.2f}" if r[5] is not None else "₹0.00"

            table_data.append([r[0], r[1], r[2], r[3], join_date_str, salary_str, r[6]])

        headers = ["ID", "NAME", "DEPARTMENT", "DESIGNATION", "JOIN DATE", "SALARY", "STATUS"]
        print(tabulate(table_data, headers=headers, tablefmt="fancy_grid"))

    except Exception as e:
        print(f"Database Error: {e}")

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


def update_status(emp_id, status):
    conn = None
    cur = None

    try:
        status = status.strip().upper()

        if status not in VALID_STATUS:
            print("Invalid status. Use ACTIVE or INACTIVE.")
            return False

        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            "UPDATE employees SET status = :1 WHERE emp_id = :2",
            (status, emp_id)
        )

        if cur.rowcount == 0:
            print("No employee found with given ID.")
            return False

        conn.commit()
        print("Status updated successfully.")
        return True

    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Database Error: {e}")
        raise

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


def get_all_employees():
    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT emp_id, name FROM employees ORDER BY emp_id")
        return cur.fetchall()

    except Exception as e:
        print(f"Database Error: {e}")
        return []

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()