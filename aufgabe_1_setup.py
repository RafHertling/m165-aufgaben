from pymongo import MongoClient

MONGO_URI = "mongodb://172.26.148.54:27017/"
client = MongoClient(MONGO_URI)

try:
    client.admin.command("ping")
    print("Verbindung zur MongoDB erfolgreich!")
    print(f"Server-Info: {client.server_info()['version']}")
    print(f"\nVorhandene Datenbanken:")
    for db_name in client.list_database_names():
        print(f"  - {db_name}")
except Exception as e:
    print(f"Verbindung fehlgeschlagen: {e}")
finally:
    client.close()
