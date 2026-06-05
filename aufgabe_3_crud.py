from pymongo import MongoClient
from datetime import datetime
from bson import ObjectId

client = MongoClient("mongodb://172.26.148.54:27017/")
db = client["restaurants"]
collection = db["restaurants"]


def aufgabe_3_1():
    print("=== Aufgabe 3.1: Stadtbezirke ===\n")
    boroughs = collection.distinct("borough")
    for borough in sorted(boroughs):
        print(f" - {borough}")
    print(f"\nAnzahl: {len(boroughs)}")


def aufgabe_3_2():
    print("\n=== Aufgabe 3.2: Top 3 Restaurants (Durchschnitt Score) ===\n")
    pipeline = [
        {"$unwind": "$grades"},
        {"$group": {
            "_id": "$_id",
            "name": {"$first": "$name"},
            "avg_score": {"$avg": "$grades.score"}
        }},
        {"$sort": {"avg_score": -1}},
        {"$limit": 3}
    ]
    results = list(collection.aggregate(pipeline))
    for i, r in enumerate(results, 1):
        print(f" {i}. {r['name']} (Durchschnitt: {r['avg_score']:.2f})")


def aufgabe_3_3():
    print("\n=== Aufgabe 3.3: Nächstes Restaurant zu 'Le Perigord' ===\n")
    le_perigord = collection.find_one({"name": "Le Perigord"})
    if not le_perigord:
        print("Restaurant 'Le Perigord' nicht gefunden.")
        return

    coords = le_perigord["address"]["coord"]
    print(f"Le Perigord Koordinaten: {coords}")

    nearest = collection.find_one(
        {
            "address.coord": {
                "$near": {
                    "$geometry": {
                        "type": "Point",
                        "coordinates": coords
                    }
                }
            },
            "name": {"$ne": "Le Perigord"}
        }
    )

    if nearest:
        print(f"Nächstes Restaurant: {nearest['name']}")
        print(f"Koordinaten: {nearest['address']['coord']}")
        print(f"Küche: {nearest.get('cuisine', 'N/A')}")
    else:
        print("Kein 2dsphere Index vorhanden. Erstelle Index...")
        collection.create_index([("address.coord", "2dsphere")])
        print("Index erstellt. Bitte Aufgabe erneut ausführen.")


def aufgabe_3_4():
    print("\n=== Aufgabe 3.4: Restaurant-Suche ===\n")

    name = input("Name (leer lassen zum Ignorieren): ").strip()
    cuisine = input("Küche (leer lassen zum Ignorieren): ").strip()

    query = {}
    if name:
        query["name"] = {"$regex": name, "$options": "i"}
    if cuisine:
        query["cuisine"] = {"$regex": cuisine, "$options": "i"}

    if not query:
        print("Bitte mindestens ein Suchkriterium angeben.")
        return []

    results = list(collection.find(query).limit(20))

    if not results:
        print("Keine Restaurants gefunden.")
        return []

    print(f"\n{len(results)} Restaurant(s) gefunden:\n")
    for i, r in enumerate(results, 1):
        print(f" {i}. {r['name']} | Küche: {r.get('cuisine', 'N/A')} | "
              f"Bezirk: {r.get('borough', 'N/A')}")

    return results


def aufgabe_3_5():
    print("\n=== Aufgabe 3.5: Bewertung vergeben ===\n")

    results = aufgabe_3_4()
    if not results:
        return

    while True:
        try:
            choice = int(input("\nRestaurant-Nummer wählen: ")) - 1
            if 0 <= choice < len(results):
                break
            print("Ungültige Nummer.")
        except ValueError:
            print("Bitte eine Zahl eingeben.")

    selected = results[choice]
    doc_id = selected["_id"]
    print(f"\nGewähltes Restaurant: {selected['name']} (ID: {doc_id})")

    while True:
        try:
            score = int(input("Bewertung (Score, 0-100): "))
            if 0 <= score <= 100:
                break
            print("Score muss zwischen 0 und 100 liegen.")
        except ValueError:
            print("Bitte eine Zahl eingeben.")

    grade = input("Note (A/B/C/D/F): ").strip().upper()

    new_grade = {
        "date": datetime.now(),
        "grade": grade,
        "score": score
    }

    collection.update_one(
        {"_id": doc_id},
        {"$push": {"grades": new_grade}}
    )

    print(f"\nBewertung hinzugefügt: Grade={grade}, Score={score}, "
          f"Datum={new_grade['date'].strftime('%Y-%m-%d %H:%M:%S')}")


def main():
    print("Restaurant CRUD Applikation")
    print("=" * 40)

    while True:
        print("\n--- Menü ---")
        print("1 - Stadtbezirke anzeigen (3.1)")
        print("2 - Top 3 Restaurants (3.2)")
        print("3 - Nächstes Restaurant zu Le Perigord (3.3)")
        print("4 - Restaurant suchen (3.4)")
        print("5 - Restaurant bewerten (3.5)")
        print("0 - Beenden")

        choice = input("\nAuswahl: ").strip()

        if choice == "1":
            aufgabe_3_1()
        elif choice == "2":
            aufgabe_3_2()
        elif choice == "3":
            aufgabe_3_3()
        elif choice == "4":
            aufgabe_3_4()
        elif choice == "5":
            aufgabe_3_5()
        elif choice == "0":
            break

    client.close()


if __name__ == "__main__":
    main()
