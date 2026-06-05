from pymongo import MongoClient
from bson import ObjectId


class Room:
    def __init__(self, name, size, _id=None):
        self._id = _id
        self.name = name
        self.size = size

    def to_dict(self):
        doc = {"name": self.name, "size": self.size}
        if self._id:
            doc["_id"] = self._id
        return doc

    @staticmethod
    def from_dict(data):
        return Room(
            name=data["name"],
            size=data["size"],
            _id=data.get("_id")
        )

    def __str__(self):
        return f"Room(name={self.name}, size={self.size}, id={self._id})"


class DaoRoom:
    def __init__(self):
        self.client = MongoClient("mongodb://172.26.148.54:27017/")
        self.collection = self.client["school"]["rooms"]

    def insert(self, room):
        result = self.collection.insert_one(room.to_dict())
        room._id = result.inserted_id
        return room

    def get_all(self):
        return [Room.from_dict(doc) for doc in self.collection.find()]

    def update(self, room):
        self.collection.update_one(
            {"_id": room._id},
            {"$set": {"name": room.name, "size": room.size}}
        )

    def delete(self, room_id):
        self.collection.delete_one({"_id": ObjectId(room_id)})


class Joke:
    def __init__(self, text, category, author, _id=None):
        self._id = _id
        self.text = text
        self.category = category if isinstance(category, list) else [category]
        self.author = author

    def to_dict(self):
        doc = {
            "text": self.text,
            "category": self.category,
            "author": self.author
        }
        if self._id:
            doc["_id"] = self._id
        return doc

    @staticmethod
    def from_dict(data):
        return Joke(
            text=data["text"],
            category=data["category"],
            author=data["author"],
            _id=data.get("_id")
        )

    def __str__(self):
        return (f"[{', '.join(self.category)}] {self.text} "
                f"- {self.author} (ID: {self._id})")


class DaoJoke:
    def __init__(self):
        self.client = MongoClient("mongodb://172.26.148.54:27017/")
        self.collection = self.client["jokes_db"]["jokes"]

    def insert(self, joke):
        result = self.collection.insert_one(joke.to_dict())
        joke._id = result.inserted_id
        return joke

    def get_category(self, category):
        results = self.collection.find({"category": category})
        return [Joke.from_dict(doc) for doc in results]

    def delete(self, joke_id):
        self.collection.delete_one({"_id": ObjectId(joke_id)})


def demo_rooms():
    print("=== Aufgabe 6.1: DAO Room ===\n")
    dao = DaoRoom()

    room = Room("A101", 30)
    dao.insert(room)
    print(f"Eingefügt: {room}")

    room.name = "A102"
    room.size = 40
    dao.update(room)
    print(f"Aktualisiert: {room}")

    all_rooms = dao.get_all()
    print(f"Alle Räume: {len(all_rooms)}")
    for r in all_rooms:
        print(f"  {r}")

    dao.delete(room._id)
    print(f"Gelöscht: {room._id}")


def demo_jokes():
    print("\n=== Aufgabe 6.2: Jokes ===\n")
    dao = DaoJoke()

    jokes = [
        Joke("Warum können Geister so schlecht lügen? Weil man durch sie hindurchsehen kann.",
             ["Wortspiel", "Geister"], "Unbekannt"),
        Joke("Was sagt ein Informatiker wenn es kalt wird? Ich kompilier mir einen Pullover.",
             ["Informatik", "Wortspiel"], "Admin"),
        Joke("Treffen sich zwei Programmierer. Sagt der eine: Hallo Welt!",
             ["Informatik"], "Dev"),
    ]

    for joke in jokes:
        dao.insert(joke)
        print(f"Eingefügt: {joke}")

    print("\nKategorie 'Informatik':")
    for joke in dao.get_category("Informatik"):
        print(f"  {joke}")

    print("\nKategorie 'Wortspiel':")
    for joke in dao.get_category("Wortspiel"):
        print(f"  {joke}")

    for joke in jokes:
        dao.delete(joke._id)
    print("\nAlle Demo-Jokes gelöscht.")


def main():
    print("DAO Aufgaben")
    print("1 - Room Demo (6.1)")
    print("2 - Jokes Demo (6.2)")
    print("3 - Beide")

    choice = input("\nAuswahl: ").strip()
    if choice == "1":
        demo_rooms()
    elif choice == "2":
        demo_jokes()
    elif choice == "3":
        demo_rooms()
        demo_jokes()


if __name__ == "__main__":
    main()
