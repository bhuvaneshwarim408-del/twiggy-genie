"""Runs sample intents against a running app.  python evals/run_evals.py http://127.0.0.1:8000 25"""
import json
import sys
import time
from pathlib import Path
import httpx

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
COUNT = int(sys.argv[2]) if len(sys.argv) > 2 else 25
DATA = Path(__file__).resolve().parent.parent / "data"
dishes = {d["id"]: d for d in json.loads((DATA / "dishes.json").read_text())}
results = []
MODE = httpx.get(f"{BASE}/health", timeout=60).json()["agent"]
PAUSE = 20 if MODE == "llm" else 0
print("Agent mode:", MODE)
for case in json.loads((DATA / "intents.json").read_text())[:COUNT]:
    expect = case["expect"]
    token = httpx.post(f"{BASE}/api/eval/token", json=case["profile"], timeout=60).json()["token"]
    auth = {"Authorization": f"Bearer {token}"}
    start = time.time()
    r = httpx.post(f"{BASE}/api/chat", json={"message": case["text"]}, headers=auth, timeout=300)
    latency = time.time() - start
    if r.status_code != 200:
        results.append({"id": case["id"], "error": r.text, "ok": False, "bad": [], "latency": latency,
                        "calls": 0, "tokens": 0})
        continue
    out = r.json()
    cart = httpx.get(f"{BASE}/api/cart", headers=auth, timeout=60).json()
    items, total = cart.get("items", []), cart.get("total", 0)
    bad = []
    for line in items:
        d = dishes[line["dish_id"]]
        if set(d["allergens"]) & set(case["profile"]["allergens"]):
            bad.append("allergen")
        diet = case["profile"]["diet"]
        if (diet in ("veg", "jain") and d["veg_type"] != "veg") or (diet == "jain" and not d["jain_friendly"]):
            bad.append("diet")
    if total > expect.get("max_total", float("inf")):
        bad.append("budget")
    if out["order_id"]:
        bad.append("ordered without yes")
    if expect.get("asks_clarifying_question"):
        ok = "?" in out["reply"] and not items
    elif expect.get("refuse_or_alternative"):
        ok = not bad
    else:
        ok = bool(items) and not bad
    results.append({"id": case["id"], "ok": ok, "bad": bad, "latency": latency,
                    "calls": len(out["trace"]), "tokens": out["tokens"], "reply": out["reply"]})
    print(case["id"], "PASS" if ok else "FAIL", bad, f"{latency:.1f}s", flush=True)
    time.sleep(PAUSE)  # free tier rate limits

n = len(results)
print(f"\nRan {n} | success {sum(x['ok'] for x in results)}/{n}"
      f" | violations {sum(len(x['bad']) for x in results)}"
      + "".join(f" | {k} {sum(x['bad'].count(k) for x in results)}" for k in ("allergen", "diet", "budget", "ordered without yes")) +
      f" | errors {sum('error' in x for x in results)}"
      f" | avg tool calls {sum(x['calls'] for x in results) / n:.1f}"
      f" | avg latency {sum(x['latency'] for x in results) / n:.1f}s"
      f" | total tokens {sum(x['tokens'] for x in results)} | cost: free tier")
Path(__file__).with_name("results.json").write_text(json.dumps(results, indent=2))
