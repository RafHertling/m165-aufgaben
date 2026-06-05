from pymongo import MongoClient
from PIL import Image, ImageDraw
import random

client = MongoClient("mongodb://172.26.148.54:27017/")
db = client["restaurants"]
collection = db["neighborhoods"]

IMG_SIZE = 800


def get_all_coordinates():
    neighborhoods = list(collection.find())
    polygons = []
    for n in neighborhoods:
        geometry = n.get("geometry", {})
        coords = geometry.get("coordinates", [])
        if coords:
            polygons.append({
                "name": n.get("name", "Unbekannt"),
                "coordinates": coords[0]
            })
    return polygons


def normalize_coords(polygons, img_size):
    all_lons = []
    all_lats = []
    for poly in polygons:
        for coord in poly["coordinates"]:
            all_lons.append(coord[0])
            all_lats.append(coord[1])

    min_lon, max_lon = min(all_lons), max(all_lons)
    min_lat, max_lat = min(all_lats), max(all_lats)

    margin = 20
    draw_size = img_size - 2 * margin

    def transform(lon, lat):
        x = margin + (lon - min_lon) / (max_lon - min_lon) * draw_size
        y = margin + (1 - (lat - min_lat) / (max_lat - min_lat)) * draw_size
        return (x, y)

    return transform


def aufgabe_8_2():
    print("=== Aufgabe 8.2: Einzelnes Polygon ===\n")
    polygons = get_all_coordinates()

    if not polygons:
        print("Keine Neighborhoods gefunden.")
        return

    print("Verfügbare Neighborhoods:")
    for i, p in enumerate(polygons[:20], 1):
        print(f"  {i}. {p['name']}")

    choice = int(input("\nNummer wählen: ")) - 1
    selected = polygons[choice]

    transform = normalize_coords([selected], IMG_SIZE)

    im = Image.new(mode="RGB", size=(IMG_SIZE, IMG_SIZE), color=(30, 30, 30))
    draw = ImageDraw.Draw(im)

    points = [transform(c[0], c[1]) for c in selected["coordinates"]]
    draw.polygon(points, outline=(0, 255, 255), width=2)

    im.show()
    print(f"Polygon '{selected['name']}' gezeichnet.")


def aufgabe_8_3():
    print("\n=== Aufgabe 8.3: Alle Polygone ===\n")
    polygons = get_all_coordinates()

    if not polygons:
        print("Keine Neighborhoods gefunden.")
        return

    transform = normalize_coords(polygons, IMG_SIZE)

    im = Image.new(mode="RGB", size=(IMG_SIZE, IMG_SIZE), color=(30, 30, 30))
    draw = ImageDraw.Draw(im)

    for poly in polygons:
        color = (random.randint(50, 255), random.randint(50, 255), random.randint(50, 255))
        points = [transform(c[0], c[1]) for c in poly["coordinates"]]
        if len(points) >= 3:
            draw.polygon(points, outline=color, width=2)

    im.show()
    print(f"{len(polygons)} Polygone gezeichnet.")


def main():
    print("Polygon-Visualisierung")
    print("1 - Einzelnes Polygon (8.2)")
    print("2 - Alle Polygone (8.3)")

    choice = input("\nAuswahl: ").strip()
    if choice == "1":
        aufgabe_8_2()
    elif choice == "2":
        aufgabe_8_3()

    client.close()


if __name__ == "__main__":
    main()
