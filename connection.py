import pymysql


def get_connection():
    return pymysql.connect(
        host="localhost",
        port=3306,
        user="root",
        password="Mysql@2026",
        database="hospital_clinic_management",
        cursorclass=pymysql.cursors.DictCursor
    )


if __name__ == "__main__":
    try:
        conn = get_connection()
        print("Database Connected Successfully")
        conn.close()
    except Exception as e:
        print(e)