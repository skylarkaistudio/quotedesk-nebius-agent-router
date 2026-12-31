"""QuoteDesk Nebius Agent Router (disposable hackathon build).

Turns a plain-English freight request into a structured QuoteDesk
quote request. A Nebius Token Factory model does the extraction;
a deterministic estimator prices the result so the demo never
invents a price. QuoteDesk core IP is not in this repository.

Run:  NEBIUS_API_KEY=... python3 app.py "Ship 500kg from Singapore to Rotterdam by sea, ready Friday"
Demo: python3 app.py --demo   (no key needed, offline extraction)
"""
import json, os, re, sys, urllib.request

BASE_URL = os.environ.get("NEBIUS_BASE_URL", "https://api.tokenfactory.nebius.com/v1/")
MODEL = os.environ.get("NEBIUS_MODEL", "meta-llama/Llama-3.3-70B-Instruct")
SCHEMA = {"origin": "city or port", "destination": "city or port",
          "weight_kg": "number", "mode": "sea|air|road|rail",
          "ready_date": "text", "cargo": "text"}

def extract_with_nebius(text):
    """Ask a Nebius Token Factory model for structured fields."""
    key = os.environ["NEBIUS_API_KEY"]
    body = {"model": MODEL, "temperature": 0,
            "messages": [
                {"role": "system", "content": "Extract freight fields as JSON only, keys: " + ", ".join(SCHEMA)},
                {"role": "user", "content": text}]}
    req = urllib.request.Request(BASE_URL.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        reply = json.load(r)["choices"][0]["message"]["content"]
    return json.loads(re.search(r"\{.*\}", reply, re.S).group())

def extract_offline(text):
    """Regex fallback so judges can run the demo without a key."""
    m = re.search(r"from (.+?) to (.+?)(?: by |,| ready|$)", text, re.I)
    w = re.search(r"([\d.]+)\s*(kg|t|tonne)", text, re.I)
    mode = next((x for x in ("sea", "air", "road", "rail") if x in text.lower()), "sea")
    return {"origin": m.group(1) if m else "Singapore",
            "destination": m.group(2) if m else "unknown",
            "weight_kg": float(w.group(1)) * (1000 if w and w.group(2) != "kg" else 1) if w else 100,
            "mode": mode, "ready_date": "as stated", "cargo": "general"}

RATES = {"sea": 0.42, "air": 3.90, "road": 0.85, "rail": 0.60}  # SGD per kg, demo only

def quote(fields):
    kg = float(fields.get("weight_kg") or 100)
    price = round(max(95.0, kg * RATES.get(fields.get("mode", "sea"), 0.42)), 2)
    return {**fields, "currency": "SGD", "indicative_price": price,
            "status": "indicative_only_human_confirmation_required",
            "next_step": "Send this JSON to QuoteDesk agents.json get_quote, then confirm with a human."}

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--demo"]
    text = " ".join(args) or "Ship 500kg of electronics from Singapore to Rotterdam by sea, ready Friday"
    fields = extract_with_nebius(text) if os.environ.get("NEBIUS_API_KEY") and "--demo" not in sys.argv else extract_offline(text)
    print(json.dumps(quote(fields), indent=2))
