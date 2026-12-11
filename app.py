import json
from flask import Flask, request, jsonify
import requests
import csv
import io
import re
from urllib.parse import unquote

app = Flask(__name__)

@app.after_request
def add_developer_credit(response):
    if response.content_type and "application/json" in response.content_type:
        try:
            data = response.get_json()
            if isinstance(data, dict):
                data["developer"] = "@cyberrax"
                response.set_data(json.dumps(data))
        except Exception:
            pass
    return response


FILE_URL = "https://drive.google.com/uc?export=download&id=1jr1uFwF2uYDSqoTJL45SaqfAUTzr3Hv2"

DATA = []

# ------------------ LOAD CSV ------------------
def load_data():
    global DATA
    if DATA:
        return DATA

    print("Loading CSV...")

    try:
        response = requests.get(FILE_URL, timeout=20)
        content = response.content.decode('utf-8', errors='ignore')

        csv_reader = csv.DictReader(io.StringIO(content))  # auto handles quotes

        for row in csv_reader:
            DATA.append(row)

        print(f"Loaded {len(DATA)} records")

    except Exception as e:
        print("Error:", e)

    return DATA


# ------------------ PHONE NORMALIZER ------------------
def normalize_phone(p):
    if not p:
        return ""

    p = unquote(str(p))
    return re.sub(r'\D', '', p)


# ------------------ SEARCH ------------------
@app.route('/search', methods=['GET'])
def search():
    email = request.args.get('email')
    phone = request.args.get('phone')
    company = request.args.get('company')
    website = request.args.get('website')

    data = load_data()
    results = []

    search_phone = normalize_phone(phone)

    for row in data:
        user_email = str(row.get("EmailAddress", "")).lower().strip()
        user_phone = normalize_phone(row.get("PHONE NUMBER"))
        user_company = str(row.get("COMPANY NAME", "")).lower()
        user_website = str(row.get("website address", "")).lower()

        # EMAIL
        if email and email.lower().strip() == user_email:
            results.append(row)

        # PHONE 🔥
        elif phone and (
            search_phone == user_phone or
            user_phone.endswith(search_phone)
        ):
            results.append(row)

        # COMPANY
        elif company and company.lower() in user_company:
            results.append(row)

        # WEBSITE
        elif website and website.lower() in user_website:
            results.append(row)

    return jsonify({
        "count": len(results),
        "results": results
    })


# ------------------ HOME ------------------
@app.route('/')
def home():
    return "API running 🚀 Use /search"


# ------------------ RUN ------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)