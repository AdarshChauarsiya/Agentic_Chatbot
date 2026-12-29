"""Loan API — a small Flask + MongoDB service the agent's `get_customer_loan` tool calls.

Run:  MONGO_URI="mongodb+srv://..." python loan.py      (serves on http://127.0.0.1:5000)
Seed: python loan.py --seed                             (inserts a few demo customers)
"""
import json
import os
import re
import sys

from bson import ObjectId
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from pymongo import MongoClient

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
MONGO_URI = os.getenv("MONGO_URI")
if not MONGO_URI:
    sys.exit("Set MONGO_URI in your environment or .env file first.")

client = MongoClient(MONGO_URI)
collection = client[os.getenv("MONGO_DB", "loandatabase")][os.getenv("MONGO_COLLECTION", "loaninfo")]
app = Flask(__name__)


class JSONEncoder(json.JSONEncoder):
    def default(self, o):
        return str(o) if isinstance(o, ObjectId) else super().default(o)


def _json(data, status=200):
    return app.response_class(JSONEncoder().encode(data), status=status, mimetype="application/json")


@app.route("/health")
def health():
    return {"status": "ok"}


@app.route("/loans", methods=["GET"])
def get_loans():
    return _json(list(collection.find().limit(200)))


@app.route("/loans", methods=["POST"])
def add_loan():
    data = request.get_json(force=True)
    result = collection.insert_one(data)
    return jsonify({"message": "Loan added", "id": str(result.inserted_id)}), 201


@app.route("/loans/<name>", methods=["GET"])
def get_loan_by_name(name):
    # case-insensitive exact match, so "adarsh" finds "Adarsh"
    loan = collection.find_one({"customerName": {"$regex": f"^{re.escape(name)}$", "$options": "i"}})
    if loan:
        return _json(loan)
    return jsonify({"error": "Loan not found"}), 404


def seed():
    demo = [
        {"customerName": "Adarsh", "loanAmount": 500000, "interestRate": 7.5, "durationMonths": 24},
        {"customerName": "Charlie", "loanAmount": 120000, "interestRate": 8.2, "durationMonths": 36},
        {"customerName": "Riley", "loanAmount": 75000, "interestRate": 9.1, "durationMonths": 12},
    ]
    for d in demo:
        collection.update_one({"customerName": d["customerName"]}, {"$set": d}, upsert=True)
    print(f"Seeded {len(demo)} demo customers.")


if __name__ == "__main__":
    if "--seed" in sys.argv:
        seed()
    else:
        app.run(host="127.0.0.1", port=int(os.getenv("LOAN_API_PORT", "5000")), debug=False)
