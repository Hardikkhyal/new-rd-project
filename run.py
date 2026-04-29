import os
from datetime import datetime
from core.employee import add_employee, list_employees, update_status, get_all_employees
from core.attendance import mark_attendance
from core.payroll import generate_payroll
from core.reports import monthly_report, salary_slip

def clear_screen():
    # Clears the terminal screen (works on Windows, Mac, and Linux)
    os.system('cls' if os.name == 'nt' else 'clear')

def display_menu():
    clear_screen()
    print("=============================================")
    print("          EMPLOYEE MANAGEMENT SYSTEM         ")
    print("=============================================")
    print("  [1] Add Employee")
    print("  [2] List Employees")
    print("  [3] Update Status")
    print("  [4] Bulk Mark Attendance")
    print("  [5] Generate Payroll")
    print("  [6] Monthly Report")
    print("  [7] Salary Slip")
    print("  [0] Exit")
    print("=============================================")

def pause():
    input("\nPress Enter to return to the main menu...")

while True:
    display_menu()
    try:
        choice = input(" Select an option (0-7): ").strip()

        if choice == "1":
            print("\n--- ADD NEW EMPLOYEE ---")
            emp_id = int(input("Emp ID: "))
            name = input("Name: ")
            dept = input("Dept: ")
            desig = input("Designation: ")
            join_date = datetime.strptime(input("Join Date (YYYY-MM-DD): "), "%Y-%m-%d").date()
            salary = float(input("Base Salary: "))
            status = input("Status (e.g., ACTIVE): ")
            
            add_employee(emp_id, name, dept, desig, join_date, salary, status)
            pause()

        elif choice == "2":
            print("\n--- ALL EMPLOYEES ---")
            list_employees()
            pause()

        elif choice == "3":
            print("\n--- UPDATE EMPLOYEE STATUS ---")
            emp_id = int(input("Emp ID: "))
            status = input("New Status: ")
            update_status(emp_id, status)
            pause()

        elif choice == "4":
            print("\n--- BULK MARK ATTENDANCE ---")
            
            date_str = input("Date (YYYY-MM-DD) [Press Enter for Today]: ").strip()
            if date_str == "":
                date = datetime.today().date()
            else:
                date = datetime.strptime(date_str, "%Y-%m-%d").date()

            employees = get_all_employees()
            
            if not employees:
                print(" No employees found in the database!")
            else:
                print(f"\nMarking attendance for {date}:")
                for emp in employees:
                    emp_id = emp[0]
                    emp_name = emp[1]
                    
                    while True:
                        ans = input(f"  Is {emp_name} (ID: {emp_id}) Present? (Y/N): ").strip().upper()
                        if ans in ['Y', 'N']:
                            break
                        print("   Please type 'Y' for Present or 'N' for Absent.")
                    
                    status = "PRESENT" if ans == 'Y' else "ABSENT"
                    mark_attendance(emp_id, date, status)
                
                print("\n Bulk attendance marked successfully for all employees!")
            pause()

        elif choice == "5":
            print("\n--- GENERATE PAYROLL ---")

            try:
                emp_id = int(input("Emp ID: ").strip())
                month = int(input("Month (1-12): ").strip())
                year = int(input("Year (YYYY): ").strip())
            except ValueError:
                print("Invalid input.")
                pause()
                continue

            try:
                generate_payroll(emp_id, month, year)

                print("\n--- GENERATED PAYROLL ---")

                row = salary_slip(emp_id, month, year)

                if not row:
                    print("No payroll data found.")
                else:
                    print(f"""
Employee ID : {row[0]}
Month       : {row[1]}
Year        : {row[2]}
Gross       : {row[3]}
Deductions  : {row[4]}
Net Salary  : {row[5]}
""")

            except Exception as e:
                print(f"Error: {e}")

            pause()

        elif choice == "6":
            print("\n--- MONTHLY REPORT ---")
            try:
                month = int(input("Month (1-12): ").strip())
                year = int(input("Year (YYYY): ").strip())
                if month < 1 or month > 12:
                    raise ValueError("Month must be between 1 and 12")
            except ValueError:
                print("Invalid input.")
                pause()
                continue

            monthly_report(month, year)
            pause()

        elif choice == "7":
            print("\n--- SALARY SLIP ---")
            try:
                emp_id = int(input("Emp ID: ").strip())
                month = int(input("Month (1-12): ").strip())
                year = int(input("Year (YYYY): ").strip())
            except ValueError:
                print("Invalid input.")
                pause()
                continue

            row = salary_slip(emp_id, month, year)

            if not row:
                print("No salary record found.")
            else:
                print(f"""
Employee ID : {row[0]}
Month       : {row[1]}
Year        : {row[2]}
Gross       : {row[3]}
Deductions  : {row[4]}
Net Salary  : {row[5]}
""")
            pause()

        elif choice == "0":
            clear_screen()
            print("Exiting Employee Management System. Goodbye!\n")
            break

        else:
            print("\n Invalid choice. Please select a number between 0 and 7.")
            pause()

    except ValueError as e:
        print(f"\n Input Error: Invalid format entered. Please try again.")
        pause()
    except EOFError:
        print("\nInput ended. Exiting Employee Management System. Goodbye!\n")
        break
    except Exception as e:
        print(f"\n An error occurred: {e}")
        pause()