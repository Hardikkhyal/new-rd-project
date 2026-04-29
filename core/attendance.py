from core.db import get_connection
from datetime import date

def mark_attendance(emp_id, date_val, status):
    if status not in ["PRESENT", "ABSENT"]:
        raise ValueError("Invalid attendance status")

    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO attendance (emp_id, date_col, status)
            VALUES (:1, :2, :3)
        """, (emp_id, date_val, status))

        conn.commit()

    except Exception as e:
        if conn:
            conn.rollback()

        if "ORA-00001" in str(e):
            print(f"Attendance already marked for ID {emp_id}")
        else:
            print(f"Database Error: {e}")
            raise

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


def count_absent(emp_id, month, year):
    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        start = date(year, month, 1)
        end = date(year+1, 1, 1) if month == 12 else date(year, month+1, 1)

        cur.execute("""
            SELECT COUNT(*) FROM attendance
            WHERE emp_id = :1
            AND status = 'ABSENT'
            AND date_col >= :2 AND date_col < :3
        """, (emp_id, start, end))

        return cur.fetchone()[0]

    except Exception as e:
        print(f"Database Error counting absences: {e}")
        return 0

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()