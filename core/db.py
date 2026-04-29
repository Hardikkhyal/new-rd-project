import oracledb
from config import ORACLE_CONFIG

def get_connection():
    try:
        dsn = oracledb.makedsn("localhost", 1521, service_name="XEPDB1")

        conn = oracledb.connect(
            user=ORACLE_CONFIG["user"],
            password=ORACLE_CONFIG["password"],
            dsn=dsn
        )

        return conn

    except oracledb.Error as e:
        print(f"Database connection failed: {e}")
        raise