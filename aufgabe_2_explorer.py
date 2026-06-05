from pymongo import MongoClient
import os


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def press_any_button():
    input("\nPress any button to return")


def show_databases(client):
    db_names = client.list_database_names()
    if not db_names:
        print("No Database")
        press_any_button()
        return None

    print("Databases")
    for name in db_names:
        print(f" - {name}")

    while True:
        selection = input("\nSelect Database: ").strip()
        if selection in db_names:
            return selection
        print(f"'{selection}' nicht gefunden. Bitte erneut wählen.")


def show_collections(client, db_name):
    db = client[db_name]
    col_names = db.list_collection_names()

    print(f"{db_name}\n")

    if not col_names:
        print("No Collection")
        press_any_button()
        return None

    print("Collections")
    for name in col_names:
        print(f" - {name}")

    while True:
        selection = input("\nSelect Collection: ").strip()
        if selection in col_names:
            return selection
        print(f"'{selection}' nicht gefunden. Bitte erneut wählen.")


def show_documents(client, db_name, col_name):
    collection = client[db_name][col_name]
    documents = list(collection.find({}, {"_id": 1}))

    print(f"{db_name}.{col_name}\n")

    if not documents:
        print("No Document")
        press_any_button()
        return None

    doc_ids = [str(doc["_id"]) for doc in documents]

    print("Documents")
    for doc_id in doc_ids:
        print(f" - {doc_id}")

    while True:
        selection = input("\nSelect Document: ").strip()
        if selection in doc_ids:
            return selection
        print(f"'{selection}' nicht gefunden. Bitte erneut wählen.")


def show_document_content(client, db_name, col_name, doc_id):
    from bson import ObjectId

    collection = client[db_name][col_name]

    try:
        query = {"_id": ObjectId(doc_id)}
    except Exception:
        query = {"_id": doc_id}

    document = collection.find_one(query)

    print(f"{db_name}.{col_name}.{doc_id}\n")

    if document:
        for key, value in document.items():
            if key != "_id":
                print(f"{key}: {value}")
    else:
        print("Document nicht gefunden.")

    press_any_button()


def main():
    client = MongoClient("mongodb://172.26.148.54:27017/")

    try:
        while True:
            clear_screen()
            db_name = show_databases(client)
            if db_name is None:
                continue

            clear_screen()
            col_name = show_collections(client, db_name)
            if col_name is None:
                continue

            clear_screen()
            doc_id = show_documents(client, db_name, col_name)
            if doc_id is None:
                continue

            clear_screen()
            show_document_content(client, db_name, col_name, doc_id)
    except KeyboardInterrupt:
        print("\nProgramm beendet.")
    finally:
        client.close()


if __name__ == "__main__":
    main()
