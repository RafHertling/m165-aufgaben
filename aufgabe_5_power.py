import psutil
import time
from datetime import datetime
from pymongo import MongoClient

MAX_LOGS = 10000


class Power:

    def __init__(self, cpu=None, ram_total=None, ram_used=None, timestamp=None):
        if cpu is not None:
            self.cpu = cpu
            self.ram_total = ram_total
            self.ram_used = ram_used
            self.timestamp = timestamp
        else:
            self.cpu = psutil.cpu_percent(interval=1)
            mem = psutil.virtual_memory()
            self.ram_total = mem.total
            self.ram_used = mem.used
            self.timestamp = datetime.now()

    def to_dict(self):
        return {
            "cpu": self.cpu,
            "ram_total": self.ram_total,
            "ram_used": self.ram_used,
            "timestamp": self.timestamp
        }

    @staticmethod
    def from_dict(data):
        return Power(
            cpu=data["cpu"],
            ram_total=data["ram_total"],
            ram_used=data["ram_used"],
            timestamp=data["timestamp"]
        )

    def __str__(self):
        ram_total_gb = self.ram_total / (1024 ** 3)
        ram_used_gb = self.ram_used / (1024 ** 3)
        return (f"[{self.timestamp.strftime('%H:%M:%S')}] "
                f"CPU: {self.cpu:5.1f}% | "
                f"RAM: {ram_used_gb:.2f}/{ram_total_gb:.2f} GB "
                f"({self.ram_used / self.ram_total * 100:.1f}%)")


def cleanup_logs(collection):
    count = collection.count_documents({})
    if count > MAX_LOGS:
        excess = count - MAX_LOGS
        oldest = collection.find().sort("timestamp", 1).limit(excess)
        ids_to_delete = [doc["_id"] for doc in oldest]
        collection.delete_many({"_id": {"$in": ids_to_delete}})
        print(f"  -> {excess} alte Logs gelöscht.")


def monitor():
    client = MongoClient("mongodb://172.26.148.54:27017/")
    db = client["power_stats"]
    collection = db["logs"]

    print("Power Monitor gestartet (Ctrl+C zum Beenden)")
    print("=" * 60)

    try:
        while True:
            power = Power()
            collection.insert_one(power.to_dict())
            print(power)
            cleanup_logs(collection)
            time.sleep(1)
    except KeyboardInterrupt:
        count = collection.count_documents({})
        print(f"\nMonitor gestoppt. {count} Logs in der Datenbank.")
    finally:
        client.close()


def show_graph():
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates

    client = MongoClient("mongodb://172.26.148.54:27017/")
    db = client["power_stats"]
    collection = db["logs"]

    logs = list(collection.find().sort("timestamp", -1).limit(100))
    logs.reverse()

    if not logs:
        print("Keine Logs vorhanden.")
        client.close()
        return

    timestamps = [log["timestamp"] for log in logs]
    cpu_values = [log["cpu"] for log in logs]
    ram_values = [log["ram_used"] / log["ram_total"] * 100 for log in logs]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 6), sharex=True)
    fig.suptitle("Power Statistics")

    ax1.plot(timestamps, cpu_values, color="blue", linewidth=1)
    ax1.set_ylabel("CPU (%)")
    ax1.set_ylim(0, 100)
    ax1.grid(True, alpha=0.3)

    ax2.plot(timestamps, ram_values, color="red", linewidth=1)
    ax2.set_ylabel("RAM (%)")
    ax2.set_ylim(0, 100)
    ax2.grid(True, alpha=0.3)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M:%S"))

    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

    client.close()


def main():
    print("Power Statistic")
    print("1 - Monitor starten (5.2 + 5.3)")
    print("2 - Graph anzeigen (5.4)")

    choice = input("\nAuswahl: ").strip()
    if choice == "1":
        monitor()
    elif choice == "2":
        show_graph()


if __name__ == "__main__":
    main()
