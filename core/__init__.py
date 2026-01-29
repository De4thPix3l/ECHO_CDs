import pymysql

# Engañamos a Django diciéndole que somos una versión moderna de mysqlclient
pymysql.version_info = (2, 2, 1, "final", 0)
pymysql.install_as_MySQLdb()