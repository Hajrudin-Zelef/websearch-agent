#!/usr/bin/env python3
"""Charge légère : N requêtes sur des endpoints publics, latence et erreurs.

Usage :
  scripts/soak.py --base http://127.0.0.1:4500 --count 1000
  scripts/soak.py --base https://exemple.fr --path /health --path /api --json
"""

from __future__ import annotations

import argparse
import json
import math
import time
import urllib.error
import urllib.request


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, math.ceil(p * len(ordered)) - 1))
    return round(ordered[index], 1)


def hit(url: str, timeout: float) -> tuple[int, float]:
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            response.read(1)
            status = response.status
    except urllib.error.HTTPError as exc:
        status = exc.code
    except Exception:  # silent-ok: le soak compte l'erreur, il ne l'avale pas
        status = 0
    return status, round((time.perf_counter() - start) * 1000, 1)


def _ok(status: int) -> bool:
    return 200 <= status < 400


def summarize(results: list[dict], elapsed: float) -> dict:
    latencies = [row["ms"] for row in results]
    by_path: dict[str, dict] = {}
    for row in results:
        bucket = by_path.setdefault(row["path"], {"requests": 0, "ok": 0, "errors": 0, "latencies": []})
        bucket["requests"] += 1
        bucket["latencies"].append(row["ms"])
        if _ok(row["status"]):
            bucket["ok"] += 1
        else:
            bucket["errors"] += 1
    for bucket in by_path.values():
        bucket["p95"] = percentile(bucket.pop("latencies"), 0.95)
    total = len(results)
    ok = sum(1 for row in results if _ok(row["status"]))
    return {
        "requests": total,
        "ok": ok,
        "errors": total - ok,
        "p50": percentile(latencies, 0.50),
        "p95": percentile(latencies, 0.95),
        "max": round(max(latencies), 1) if latencies else 0.0,
        "rps": round(total / elapsed, 1) if elapsed > 0 else 0.0,
        "by_path": by_path,
    }


def run(base: str, paths: list[str], count: int, timeout: float) -> dict:
    base = base.rstrip("/")
    results = []
    started = time.perf_counter()
    for index in range(count):
        path = paths[index % len(paths)]
        status, ms = hit(base + path, timeout)
        results.append({"path": path, "status": status, "ms": ms})
    return summarize(results, time.perf_counter() - started)


def main() -> int:
    parser = argparse.ArgumentParser(description="Soak léger WebSearch Agent")
    parser.add_argument("--base", default="http://127.0.0.1:4500", help="URL de base")
    parser.add_argument("--path", action="append", default=None,
                        help="chemin à tester (répétable, défaut /health et /api)")
    parser.add_argument("--count", type=int, default=1000, help="nombre de requêtes")
    parser.add_argument("--timeout", type=float, default=5.0, help="timeout par requête")
    parser.add_argument("--json", action="store_true", help="sortie JSON")
    parser.add_argument("--fail-on-error", action="store_true", help="code 1 si erreur")
    args = parser.parse_args()

    paths = args.path or ["/health", "/api"]
    summary = run(args.base, paths, max(1, args.count), args.timeout)

    if args.json:
        print(json.dumps(summary, ensure_ascii=False))
    else:
        print(f"{summary['requests']} requêtes — ok {summary['ok']}, erreurs {summary['errors']}")
        print(f"p50 {summary['p50']} ms · p95 {summary['p95']} ms · max {summary['max']} ms "
              f"· {summary['rps']} req/s")
        for path, bucket in summary["by_path"].items():
            print(f"  {path}: {bucket['ok']}/{bucket['requests']} ok, p95 {bucket['p95']} ms")

    return 1 if args.fail_on_error and summary["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
