import os
from pymongo import MongoClient


def aufgabe_4_1():
    print("=== Aufgabe 4.1: Umgebungsvariable PATH ===\n")
    path = os.environ.get("PATH", "Nicht gefunden")
    for p in path.split(os.pathsep):
        print(f" - {p}")


def aufgabe_4_2():
    print("\n=== Aufgabe 4.2: Connection-String aus Umgebungsvariable ===\n")

    mongo_uri = os.environ.get("MONGO_URI")

    if not mongo_uri:
        print("Umgebungsvariable MONGO_URI nicht gesetzt.")
        print("Verwende Standard: mongodb://localhost:27017/")
        mongo_uri = "mongodb://172.26.148.54:27017/"

    print(f"Connection-String: {mongo_uri}")

    client = MongoClient(mongo_uri)
    try:
        client.admin.command("ping")
        print("Verbindung erfolgreich!")
        print(f"MongoDB Version: {client.server_info()['version']}")
    except Exception as e:
        print(f"Verbindung fehlgeschlagen: {e}")
    finally:
        client.close()


if __name__ == "__main__":
    aufgabe_4_1()
    aufgabe_4_2()
