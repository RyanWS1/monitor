import mysql.connector
dbconfig = {
    'host' : '127.0.0.1',
    'user': 'root',
    'password': '1598753',
    'database' : 'monitorDB'}
conexao = mysql.connector.connect(**dbconfig)

cursor = conexao.cursor()

_SQL = """show tables"""
cursor.execute(_SQL)


