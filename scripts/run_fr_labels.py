"""Pilote d'etiquetage FR (etape 4) : deepseek-v4.1-flash sur OpenCode Go.

Usage (agent local, sur le serveur) :
  python scripts/run_fr_labels.py --db data/corpus.sqlite.backup \
      --sample 200 --concurrency 4 [--dry-run]

- Cle lue via le resolveur de secrets du serveur (OPENCODE_API_KEY,
  environnement ou config), jamais dans le code.
- Jamais de modele gratuit, OpenRouter ou LiteLLM : endpoint OpenCode Go
  uniquement, repli gpt-6-luna sur le meme endpoint.
- 3 retries avec backoff et jitter sur 429/5xx/timeout ; bascule immediate
  sur le repli en cas de 404 / modele inconnu.
- Checkpoint JSONL reprenable dans le dossier de sortie overlay.
- Rapport eval/rag-fr-labels/pilot-report.json et revue humaine
  eval/rag-fr-labels/pilot-review.md (60 etiquettes au hasard).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sqlite3
import sys
import time
import uuid
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sources import fr_labeling as fl  # noqa: E402

OPENCODE_GO_URL = "https://opencode.ai/inference/go/openai/v1/chat/completions"
PRIMARY_MODEL = "deepseek-v4.1-flash"
FALLBACK_MODEL = "gpt-6-luna"
DEFAULT_SEED = 20261221


class CallResult:
    def __init__(self, content, model, latency_ms, prompt_tokens=0,
                 completion_tokens=0, cost_usd=None, errors=None):
        self.content = content
        self.model = model
        self.latency_ms = latency_ms
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens
        self.cost_usd = cost_usd
        self.errors = errors or {}


class LabelCallError(RuntimeError):
    def __init__(self, message: str, errors: dict[str, int]):
        super().__init__(message)
        self.errors = errors


def _default_transport(url: str, headers: dict, payload: dict, timeout: float):
    import requests

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
    except requests.Timeout as exc:
        raise TimeoutError(str(exc)) from exc
    try:
        data = resp.json()
    except ValueError:
        data = {"error": resp.text[:500]}
    return resp.status_code, data


class OpenCodeGoClient:
    """Client synchrone OpenCode Go, retries et repli, transport injectable."""

    def __init__(
        self,
        api_key: str | None = None,
        *,
        primary: str = PRIMARY_MODEL,
        fallback: str = FALLBACK_MODEL,
        transport: Callable | None = None,
        sleep: Callable[[float], None] = time.sleep,
        jitter: Callable[[], float] | None = None,
        timeout: float = 60.0,
        max_retries: int = 3,
    ):
        if api_key is None:
            from core.secrets import get_secret

            api_key = get_secret("OPENCODE_API_KEY")
        if not api_key:
            raise RuntimeError(
                "OPENCODE_API_KEY absente (environnement ou config serveur)"
            )
        self._api_key = api_key
        self.primary = primary
        self.fallback = fallback
        self._transport = transport or _default_transport
        self._sleep = sleep
        self._jitter = jitter or (lambda: random.uniform(0, 0.5))
        self.timeout = timeout
        self.max_retries = max_retries
        self._session = str(uuid.uuid5(
            uuid.NAMESPACE_URL, "websearch-agent:fr-labels-pilot"
        ))

    def _attempt(self, model: str, prompt: dict) -> tuple[int, dict]:
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
            "x-opencode-session": self._session,
        }
        payload = {
            "model": model,
            "temperature": prompt.get("temperature", 0),
            "messages": [
                {"role": "system", "content": prompt["system"]},
                {"role": "user", "content": prompt["user"]},
            ],
        }
        return self._transport(OPENCODE_GO_URL, headers, payload, self.timeout)

    def call(self, prompt: dict) -> CallResult:
        errors: Counter[str] = Counter()
        started = time.perf_counter()
        models = [self.primary, self.fallback]
        last_error = ""
        for model_index, model in enumerate(models):
            for attempt in range(self.max_retries + 1):
                try:
                    status, data = self._attempt(model, prompt)
                except TimeoutError:
                    status, data = 0, {}
                    errors["timeout"] += 1
                    last_error = "timeout"
                else:
                    if status == 200:
                        usage = data.get("usage") or {}
                        content = (
                            ((data.get("choices") or [{}])[0].get("message") or {})
                            .get("content") or ""
                        )
                        cost = usage.get("cost")
                        if not cost:
                            cost = self._catalog_cost(
                                model,
                                int(usage.get("prompt_tokens") or 0),
                                int(usage.get("completion_tokens") or 0),
                            )
                        return CallResult(
                            content=content,
                            model=model,
                            latency_ms=round(
                                (time.perf_counter() - started) * 1000, 1
                            ),
                            prompt_tokens=int(usage.get("prompt_tokens") or 0),
                            completion_tokens=int(
                                usage.get("completion_tokens") or 0
                            ),
                            cost_usd=float(cost) if cost else None,
                            errors=dict(errors),
                        )
                    errors[str(status)] += 1
                    last_error = f"HTTP {status}: {str(data)[:200]}"
                    if status == 404 or (
                        status == 400 and "model" in str(data).lower()
                    ):
                        break  # modele inconnu : bascule immediate sur le repli
                    if status != 429 and status < 500:
                        raise LabelCallError(last_error, dict(errors))
                if attempt < self.max_retries:
                    self._sleep((2 ** attempt) + self._jitter())
            # Retries epuises ou 404 : modele suivant (repli), sinon echec.
            if model_index == len(models) - 1:
                raise LabelCallError(
                    f"echec apres retries/repli: {last_error}", dict(errors)
                )
        raise LabelCallError("echec inconnu", dict(errors))  # pragma: no cover

    @staticmethod
    def _catalog_cost(model: str, prompt_tokens: int, completion_tokens: int):
        try:
            from core.model_catalog import estimate_cost

            return estimate_cost(model, prompt_tokens, completion_tokens)
        except Exception:
            return None


def _load_rows(db: Path) -> list[dict[str, Any]]:
    if ".backup" not in db.name:
        raise ValueError(
            f"refus: {db.name} n'est pas une copie .backup "
            "(jamais la base de production)"
        )
    if not db.is_file():
        raise ValueError(f"base introuvable: {db}")
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        rows = conn.execute(
            "SELECT path, corpus, title, body, sha256 FROM chunks"
        ).fetchall()
    except sqlite3.Error as exc:
        raise ValueError(f"lecture impossible: {exc}") from exc
    finally:
        conn.close()
    return [
        {"path": path, "corpus": corpus, "title": title, "body": body,
         "sha256": sha}
        for path, corpus, title, body, sha in rows
    ]


def _stratified_sample(
    rows: list[dict[str, Any]], sample: int, seed: int
) -> list[dict[str, Any]]:
    """Tirage deterministe stratifie par collection (round-robin)."""
    by_collection: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_collection[str(row.get("corpus") or "")].append(row)
    for collection_rows in by_collection.values():
        collection_rows.sort(
            key=lambda r: hashlib.sha256(
                f"{seed}:{r['path']}".encode("utf-8")
            ).hexdigest()
        )
    picked: list[dict[str, Any]] = []
    queues = [by_collection[name] for name in sorted(by_collection)]
    while len(picked) < sample and any(queues):
        for queue in queues:
            if queue and len(picked) < sample:
                picked.append(queue.pop(0))
    return picked


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    pos = (len(ordered) - 1) * (pct / 100.0)
    low = int(pos)
    high = min(low + 1, len(ordered) - 1)
    return round(ordered[low] + (ordered[high] - ordered[low]) * (pos - low), 1)


def _read_checkpoint(path: Path) -> dict[str, dict[str, Any]]:
    done: dict[str, dict[str, Any]] = {}
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    label = json.loads(line)
                except ValueError:
                    continue
                if label.get("path"):
                    done[label["path"]] = label
    return done


def run_pilot(
    *,
    db: Path,
    sample: int = 200,
    concurrency: int = 4,
    seed: int = DEFAULT_SEED,
    out_dir: Path,
    holdout_path: Path,
    report_path: Path,
    review_path: Path,
    dry_run: bool = False,
    exclude_holdout: bool = True,
    client: Any = None,
) -> dict[str, Any]:
    rows = _load_rows(db)
    excluded = (
        fl.load_holdout_exclusions(holdout_path)
        if exclude_holdout and Path(holdout_path).is_file() else set()
    )
    en_rows = [r for r in rows if fl.is_english_text(str(r.get("body") or ""))]
    selected = fl.select_candidates(
        rows, excluded, exclude_holdout=exclude_holdout
    )
    sampled = _stratified_sample(selected, sample, seed)
    selection = {
        "total_fiches": len(rows),
        "excluded_language": len(rows) - len(en_rows),
        "excluded_holdout": len(en_rows) - len(selected),
        "en_selected": len(selected),
        "sampled": len(sampled),
        "by_collection_sampled": dict(sorted(Counter(
            str(r.get("corpus") or "") for r in sampled
        ).items())),
    }
    report: dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "dry_run": dry_run,
        "prompt_version": fl.PROMPT_VERSION,
        "primary_model": PRIMARY_MODEL,
        "fallback_model": FALLBACK_MODEL,
        "exclude_holdout": exclude_holdout,
        "seed": seed,
        "selection": selection,
        "sampled": len(sampled),
    }
    if dry_run:
        report["sample_paths"] = [r["path"] for r in sampled]
        return report

    if client is None:
        client = OpenCodeGoClient()
    out_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_path = out_dir / "checkpoint.jsonl"
    done = _read_checkpoint(checkpoint_path)
    todo = [
        row for row in sampled
        if not (
            row["path"] in done
            and done[row["path"]].get("source_sha256") == row.get("sha256")
            and done[row["path"]].get("prompt_version") == fl.PROMPT_VERSION
        )
    ]
    resumed = len(sampled) - len(todo)

    stats = {
        "attempted": 0, "valid_json": 0, "format_ok": 0,
        "errors": Counter(), "latencies": [], "cost": 0.0,
        "cost_known": 0, "models": Counter(), "failures": [],
    }

    def work(row: dict[str, Any]):
        prompt = fl.build_prompt(str(row.get("title") or ""),
                                 str(row.get("body") or ""))
        result = client.call(prompt)
        try:
            label = json.loads(result.content)
        except ValueError:
            return row, result, None, ["JSON invalide"]
        errors = fl.validate_label(label, str(row.get("title") or ""))
        return row, result, label, errors

    rejects_path = out_dir / "rejects.jsonl"
    with checkpoint_path.open("a", encoding="utf-8") as checkpoint, \
            rejects_path.open("a", encoding="utf-8") as rejects:
        with ThreadPoolExecutor(max_workers=max(1, concurrency)) as pool:
            futures = {pool.submit(work, row): row for row in todo}
            for future in as_completed(futures):
                row = futures[future]
                stats["attempted"] += 1
                try:
                    _, result, label, errors = future.result()
                except LabelCallError as exc:
                    stats["errors"].update(exc.errors)
                    stats["failures"].append(
                        {"path": row["path"], "error": str(exc)}
                    )
                    continue
                except Exception as exc:  # jamais perdre le pilote sur 1 fiche
                    stats["failures"].append(
                        {"path": row["path"], "error": f"{type(exc).__name__}: {exc}"}
                    )
                    continue
                stats["errors"].update(result.errors)
                stats["latencies"].append(result.latency_ms)
                stats["models"][result.model] += 1
                if result.cost_usd is not None:
                    stats["cost"] += result.cost_usd
                    stats["cost_known"] += 1
                if label is not None:
                    stats["valid_json"] += 1
                if errors:
                    stats["failures"].append(
                        {"path": row["path"], "error": "; ".join(errors)}
                    )
                    # Sortie rejetee conservee pour analyse, jamais dans le
                    # checkpoint des valides : redemandee au prochain run.
                    rejects.write(json.dumps({
                        "path": row["path"],
                        "title_en": row.get("title") or "",
                        "excerpt_300": fl.clean_body(
                            str(row.get("body") or ""), max_chars=300
                        ),
                        "raw_output": result.content,
                        "parsed_output": label,
                        "reject_reasons": errors,
                        "model": result.model,
                        "prompt_version": fl.PROMPT_VERSION,
                        "generated_at": datetime.now(timezone.utc).strftime(
                            "%Y-%m-%dT%H:%M:%SZ"
                        ),
                    }, ensure_ascii=False) + "\n")
                    rejects.flush()
                    continue
                stats["format_ok"] += 1
                record = {
                    "path": row["path"],
                    "source_sha256": row.get("sha256", ""),
                    "title_fr": label["title_fr"].strip(),
                    "keywords_fr": [kw.strip() for kw in label["keywords_fr"]],
                    "summary_fr": label["summary_fr"].strip(),
                    "model": result.model,
                    "prompt_version": fl.PROMPT_VERSION,
                    "generated_at": datetime.now(timezone.utc).strftime(
                        "%Y-%m-%dT%H:%M:%SZ"
                    ),
                }
                done[row["path"]] = record
                checkpoint.write(json.dumps(record, ensure_ascii=False) + "\n")
                checkpoint.flush()
                label_file = out_dir / (row["path"] + ".json")
                label_file.parent.mkdir(parents=True, exist_ok=True)
                label_file.write_text(
                    json.dumps(record, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )

    attempted = stats["attempted"]
    report.update({
        "resumed_from_checkpoint": resumed,
        "attempted": attempted,
        "labels_written_total": sum(
            1 for row in sampled if row["path"] in done
        ),
        "valid_json_rate": round(stats["valid_json"] / attempted, 4)
        if attempted else None,
        "format_rate": round(stats["format_ok"] / attempted, 4)
        if attempted else None,
        "errors_by_type": dict(sorted(stats["errors"].items())),
        "models_used": dict(sorted(stats["models"].items())),
        "latency_ms_p50": _percentile(stats["latencies"], 50),
        "latency_ms_p95": _percentile(stats["latencies"], 95),
        "cost_total_usd": round(stats["cost"], 6),
        "cost_per_fiche_usd": round(stats["cost"] / stats["cost_known"], 6)
        if stats["cost_known"] else None,
        "cost_known_calls": stats["cost_known"],
        "failures": stats["failures"],
    })
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    _write_review(review_path, sampled, done, seed)
    return report


def _write_review(
    review_path: Path,
    sampled: list[dict[str, Any]],
    done: dict[str, dict[str, Any]],
    seed: int,
    count: int = 60,
) -> None:
    labelled = [row for row in sampled if row["path"] in done]
    rng = random.Random(seed)
    rng.shuffle(labelled)
    lines = [
        "# Pilote etiquettes FR — revue humaine",
        "",
        f"{min(count, len(labelled))} etiquettes tirees au hasard "
        f"(graine {seed}). Pour chacune : fidelite au contenu, invention, "
        "utilite des mots-cles pour une question en francais.",
        "",
    ]
    for index, row in enumerate(labelled[:count], start=1):
        label = done[row["path"]]
        excerpt = fl.clean_body(str(row.get("body") or ""), max_chars=300)
        lines += [
            f"## {index}. {row['path']}",
            "",
            f"- **Titre EN** : {row.get('title') or ''}",
            f"- **Extrait** : {excerpt}",
            f"- **title_fr** : {label['title_fr']}",
            f"- **keywords_fr** : {', '.join(label['keywords_fr'])}",
            f"- **summary_fr** : {label['summary_fr']}",
            f"- **modele** : {label.get('model', '')}",
            "",
        ]
    review_path.parent.mkdir(parents=True, exist_ok=True)
    review_path.write_text("\n".join(lines), encoding="utf-8")


def export_rejects(
    out_dir: Path, dest: Path, count: int, seed: int = DEFAULT_SEED
) -> int:
    """Exporte N rejets au hasard en markdown, sans aucun appel IA."""
    rejects_path = Path(out_dir) / "rejects.jsonl"
    records: dict[str, dict[str, Any]] = {}
    if rejects_path.is_file():
        for line in rejects_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    record = json.loads(line)
                except ValueError:
                    continue
                if record.get("path"):
                    records[record["path"]] = record  # dernier rejet par fiche
    pool = list(records.values())
    rng = random.Random(seed)
    rng.shuffle(pool)
    picked = pool[:count]
    lines = [
        "# Pilote etiquettes FR — sorties rejetees",
        "",
        f"{len(picked)} rejets tires au hasard (graine {seed}) sur "
        f"{len(pool)} fiches rejetees. Aucun appel IA pour cet export.",
        "",
    ]
    for index, record in enumerate(picked, start=1):
        lines += [
            f"## {index}. {record['path']}",
            "",
            f"- **Titre EN** : {record.get('title_en') or ''}",
            f"- **Extrait** : {record.get('excerpt_300') or ''}",
            f"- **Raisons du rejet** : {'; '.join(record.get('reject_reasons') or [])}",
            f"- **modele** : {record.get('model', '')}",
            "",
            "```json",
            json.dumps(record.get("parsed_output"), ensure_ascii=False, indent=2)
            if record.get("parsed_output") is not None
            else str(record.get("raw_output") or ""),
            "```",
            "",
        ]
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(lines), encoding="utf-8")
    return len(picked)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pilote etiquettes FR")
    parser.add_argument("--db", type=Path,
                        default=ROOT / "data" / "corpus.sqlite.backup")
    parser.add_argument("--sample", type=int, default=200)
    parser.add_argument("--concurrency", type=int, default=4)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--sample-seed", type=int, default=None,
                        help="Graine du tirage d'echantillon (nouvel echantillon "
                             "de validation, distinct du pilote)")
    parser.add_argument("--out", type=Path,
                        default=ROOT / "data" / "corpus-overlay" / "fr-labels")
    parser.add_argument("--holdout", type=Path,
                        default=ROOT / "eval" / "rag-fr-labels" / "holdout-v4.json")
    parser.add_argument("--report", type=Path,
                        default=ROOT / "eval" / "rag-fr-labels" / "pilot-report.json")
    parser.add_argument("--review", type=Path,
                        default=ROOT / "eval" / "rag-fr-labels" / "pilot-review.md")
    parser.add_argument("--dry-run", action="store_true",
                        help="Selection seulement, aucun appel IA")
    parser.add_argument("--export-rejects", type=int, default=None,
                        metavar="N",
                        help="Exporte N rejets au hasard, sans appel IA")
    parser.add_argument("--rejects-out", type=Path,
                        default=ROOT / "eval" / "rag-fr-labels" / "pilot-rejects.md")
    parser.add_argument("--no-exclude-holdout", action="store_true",
                        help="Rollout uniquement : etiqueter aussi le holdout v4")
    args = parser.parse_args(argv)
    if args.export_rejects is not None:
        exported = export_rejects(
            args.out, args.rejects_out, args.export_rejects, seed=args.seed
        )
        print(f"{exported} rejets exportes -> {args.rejects_out}")
        return 0
    try:
        report = run_pilot(
            db=args.db, sample=args.sample, concurrency=args.concurrency,
            seed=args.sample_seed if args.sample_seed is not None else args.seed, out_dir=args.out, holdout_path=args.holdout,
            report_path=args.report, review_path=args.review,
            dry_run=args.dry_run,
            exclude_holdout=not args.no_exclude_holdout,
        )
    except (ValueError, RuntimeError) as exc:
        print(f"Erreur: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
