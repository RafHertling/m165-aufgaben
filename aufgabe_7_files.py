import os
import gridfs
from pymongo import MongoClient


client = MongoClient("mongodb://172.26.148.54:27017/")
db = client["file_storage"]
fs = gridfs.GridFS(db)


def save_file(filepath):
    filename = os.path.basename(filepath)
    with open(filepath, "rb") as f:
        file_id = fs.put(f, filename=filename)
    print(f"Datei '{filename}' gespeichert. ID: {file_id}")
    return file_id


def restore_file(file_id, output_path):
    grid_out = fs.get(file_id)
    with open(output_path, "wb") as f:
        f.write(grid_out.read())
    print(f"Datei wiederhergestellt: {output_path}")


def list_files():
    files = list(db["fs.files"].find())
    if not files:
        print("Keine Dateien gespeichert.")
        return
    for f in files:
        print(f"  {f['filename']} | ID: {f['_id']} | Grösse: {f['length']} Bytes")


fs_album = gridfs.GridFS(db, collection="photos")


def add_photo_to_album(filepath, album_name):
    filename = os.path.basename(filepath)
    with open(filepath, "rb") as f:
        file_id = fs_album.put(
            f,
            filename=filename,
            metadata={"album": album_name}
        )
    print(f"Foto '{filename}' zum Album '{album_name}' hinzugefügt. ID: {file_id}")
    return file_id


def list_albums():
    albums = db["photos.files"].distinct("metadata.album")
    if not albums:
        print("Keine Alben vorhanden.")
        return albums
    print("Alben:")
    for album in albums:
        count = db["photos.files"].count_documents({"metadata.album": album})
        print(f"  - {album} ({count} Fotos)")
    return albums


def download_album(album_name, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    files = db["photos.files"].find({"metadata.album": album_name})
    count = 0
    for file_doc in files:
        grid_out = fs_album.get(file_doc["_id"])
        output_path = os.path.join(output_dir, file_doc["filename"])
        with open(output_path, "wb") as f:
            f.write(grid_out.read())
        print(f"  Heruntergeladen: {output_path}")
        count += 1
    print(f"{count} Fotos aus Album '{album_name}' heruntergeladen.")


def main():
    print("GridFS File Manager")
    print("=" * 40)

    while True:
        print("\n--- Menü ---")
        print("1 - Datei speichern (7.1)")
        print("2 - Datei wiederherstellen (7.1)")
        print("3 - Alle Dateien anzeigen")
        print("4 - Foto zu Album hinzufügen (7.2)")
        print("5 - Alben anzeigen (7.2)")
        print("6 - Album herunterladen (7.2)")
        print("0 - Beenden")

        choice = input("\nAuswahl: ").strip()

        if choice == "1":
            path = input("Dateipfad: ").strip()
            if os.path.exists(path):
                save_file(path)
            else:
                print("Datei nicht gefunden.")

        elif choice == "2":
            list_files()
            file_id_str = input("File-ID: ").strip()
            output = input("Ausgabepfad: ").strip()
            from bson import ObjectId
            restore_file(ObjectId(file_id_str), output)

        elif choice == "3":
            list_files()

        elif choice == "4":
            path = input("Foto-Pfad: ").strip()
            album = input("Album-Name: ").strip()
            if os.path.exists(path):
                add_photo_to_album(path, album)
            else:
                print("Datei nicht gefunden.")

        elif choice == "5":
            list_albums()

        elif choice == "6":
            list_albums()
            album = input("Album-Name: ").strip()
            output_dir = input("Ausgabe-Ordner: ").strip()
            download_album(album, output_dir)

        elif choice == "0":
            break

    client.close()


if __name__ == "__main__":
    main()
