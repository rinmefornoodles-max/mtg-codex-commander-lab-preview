#!/usr/bin/env python3
"""Build a same-origin Commander precon catalog for the static GitHub Pages preview.

Uses MTGJSON's DeckList + individual deck files, then writes compact JSON files under
 data/precons so browsers never need cross-origin access to MTGJSON at runtime.
"""
from __future__ import annotations

import concurrent.futures
import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "precons"
INDEX_URLS = [
    "https://mtgjson.com/api/v5/DeckList.json",
    "https://www.mtgjson.com/api/v5/DeckList.json",
]
DECK_BASE_URLS = [
    "https://mtgjson.com/api/v5/decks",
    "https://www.mtgjson.com/api/v5/decks",
]
UA = "MTG-Codex-Commander-Lab-Preview/1.3 (+GitHub Pages static catalog builder)"


def fetch_json(url: str, attempts: int = 3, timeout: int = 40):
    last = None
    for attempt in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001 - retry network/provider errors
            last = exc
            if attempt + 1 < attempts:
                time.sleep(1.0 + attempt * 1.5)
    raise RuntimeError(f"Could not download {url}: {last}")


def fetch_from_candidates(urls):
    errors = []
    for url in urls:
        try:
            return fetch_json(url)
        except Exception as exc:  # noqa: BLE001
            errors.append(str(exc))
    raise RuntimeError(" | ".join(errors[-2:]))


def deck_urls(file_name: str):
    name = str(file_name or "").strip().lstrip("/")
    if not name.lower().endswith(".json"):
        name += ".json"
    encoded = urllib.parse.quote(name, safe="")
    return [f"{base}/{encoded}" for base in DECK_BASE_URLS]


def safe_file_name(entry: dict) -> str:
    stem = re.sub(r"[^a-z0-9]+", "-", str(entry.get("name", "deck")).lower()).strip("-")[:64] or "deck"
    digest = hashlib.sha1(f"{entry.get('code','')}|{entry.get('fileName','')}".encode()).hexdigest()[:10]
    return f"{stem}-{digest}.json"


def count_of(card: dict) -> int:
    try:
        return max(1, int(card.get("count", card.get("quantity", card.get("qty", 1))) or 1))
    except Exception:
        return 1


def normalize_deck(payload: dict, meta: dict) -> dict:
    deck = payload.get("data", payload) if isinstance(payload, dict) else {}
    main = deck.get("mainBoard") or deck.get("mainboard") or deck.get("main") or deck.get("cards") or []
    side = deck.get("sideBoard") or deck.get("sideboard") or []
    board = main if main else side
    commanders = deck.get("commander") or deck.get("commanders") or []

    commander_names = []
    for card in commanders:
        if not isinstance(card, dict) or not card.get("name"):
            continue
        commander_names.extend([card["name"]] * count_of(card))

    by_name = {}
    for card in board:
        if not isinstance(card, dict) or not card.get("name"):
            continue
        key = re.sub(r"\s+", " ", card["name"].strip()).lower()
        ids = card.get("identifiers") or {}
        prior = by_name.setdefault(key, {
            "name": card["name"],
            "count": 0,
            "scryfallId": ids.get("scryfallId", ""),
            "scryfallOracleId": ids.get("scryfallOracleId", ""),
        })
        prior["count"] += count_of(card)
        prior["scryfallId"] = prior.get("scryfallId") or ids.get("scryfallId", "")
        prior["scryfallOracleId"] = prior.get("scryfallOracleId") or ids.get("scryfallOracleId", "")

    for name in commander_names:
        key = re.sub(r"\s+", " ", name.strip()).lower()
        if key not in by_name:
            by_name[key] = {"name": name, "count": 1, "scryfallId": "", "scryfallOracleId": ""}

    entries = []
    for card in by_name.values():
        item = {"name": card["name"], "count": int(card["count"])}
        if card.get("scryfallId"):
            item["scryfallId"] = card["scryfallId"]
        if card.get("scryfallOracleId"):
            item["scryfallOracleId"] = card["scryfallOracleId"]
        entries.append(item)

    if not entries:
        raise RuntimeError("deck contained no readable cards")

    return {
        "name": deck.get("name") or meta.get("name") or "Commander precon",
        "entries": entries,
        "commanderNames": commander_names,
        "releaseDate": deck.get("releaseDate") or meta.get("releaseDate") or "",
        "type": deck.get("type") or meta.get("type") or "Commander Deck",
    }


def is_commander_product(meta: dict) -> bool:
    text = f"{meta.get('type','')} {meta.get('name','')}".lower()
    # MTGJSON identifies Commander products with Commander in their deck type/name.
    # This intentionally excludes unrelated 60-card products from the playtest picker.
    return "commander" in text


def build_one(meta: dict):
    raw = fetch_from_candidates(deck_urls(meta.get("fileName", "")))
    normalized = normalize_deck(raw, meta)
    local_file = safe_file_name(meta)
    path = OUT / local_file
    path.write_text(json.dumps(normalized, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    return {
        "name": meta.get("name", normalized["name"]),
        "fileName": meta.get("fileName", ""),
        "code": meta.get("code", ""),
        "releaseDate": meta.get("releaseDate", ""),
        "type": meta.get("type", "Commander Deck"),
        "cardCount": sum(int(x.get("count", 1)) for x in normalized["entries"]),
        "localFile": local_file,
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    index_payload = fetch_from_candidates(INDEX_URLS)
    raw_index = index_payload.get("data", index_payload) if isinstance(index_payload, dict) else index_payload
    candidates = [x for x in (raw_index or []) if isinstance(x, dict) and x.get("name") and x.get("fileName") and is_commander_product(x)]
    if not candidates:
        raise SystemExit("MTGJSON returned no Commander products; refusing to overwrite the local catalog.")

    print(f"Building {len(candidates)} Commander precons…")
    # Remove prior generated JSON while preserving .gitkeep until a successful build.
    for old in OUT.glob("*.json"):
        old.unlink()

    results, failures = [], []
    workers = min(8, max(2, (os.cpu_count() or 2)))
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        future_map = {pool.submit(build_one, meta): meta for meta in candidates}
        done = 0
        for future in concurrent.futures.as_completed(future_map):
            meta = future_map[future]
            done += 1
            try:
                results.append(future.result())
            except Exception as exc:  # noqa: BLE001
                failures.append((meta.get("name", "Unknown"), str(exc)))
            if done % 25 == 0 or done == len(candidates):
                print(f"  {done}/{len(candidates)} processed ({len(failures)} failures)")

    # A few historical products can disappear upstream; do not fail the entire useful catalog.
    minimum = max(25, int(len(candidates) * 0.75))
    if len(results) < minimum:
        raise SystemExit(f"Only {len(results)} of {len(candidates)} precons were built; refusing partial catalog. Failures: {failures[:5]}")

    results.sort(key=lambda x: (x.get("releaseDate", ""), x.get("name", "")), reverse=True)
    (OUT / "index.json").write_text(json.dumps({"data": results}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Wrote {len(results)} precons to {OUT.relative_to(ROOT)}")
    if failures:
        print(f"Skipped {len(failures)} upstream deck files. First few:")
        for name, err in failures[:10]:
            print(f" - {name}: {err}")


if __name__ == "__main__":
    main()
