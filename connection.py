import pymysql

def get_connection():
    connection =  pymysql.connect(
        host="localhost",
        user="root",
        password="Mysql@2026",
        database="hospital_clinic_management",
        port=3306
    )
    return connection