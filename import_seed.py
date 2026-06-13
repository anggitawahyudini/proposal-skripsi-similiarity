import os
from pathlib import Path

from bson import json_util
from dotenv import load_dotenv
from pymongo import MongoClient


load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "skripsi_similarity_v2")
SEED_DIR = Path("seed_data")


def load_json_collection(path):
    return json_util.loads(path.read_text(encoding="utf-8"))


def import_collection(db, collection_name, documents):
    collection = db[collection_name]
    collection.delete_many({})
    if documents:
        collection.insert_many(documents)
    return len(documents)


def main():
    if not MONGO_URI:
        raise RuntimeError("MONGO_URI belum diatur. Salin .env.example ke .env lalu isi koneksi MongoDB.")

    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=10000)
    client.admin.command("ping")
    db = client[MONGO_DB_NAME]

    imported = {}
    for path in sorted(SEED_DIR.glob("*.json")):
        if path.name == "manifest.json":
            continue
        collection_name = path.stem
        documents = load_json_collection(path)
        imported[collection_name] = import_collection(db, collection_name, documents)

    print(f"Import selesai ke database: {MONGO_DB_NAME}")
    for name, count in imported.items():
        print(f"- {name}: {count} dokumen")


if __name__ == "__main__":
    main()
