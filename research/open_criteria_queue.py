"""Coordinate the existing EX jobs with one review-only evidence queue."""
import argparse
from datetime import UTC, datetime
from hashlib import sha256
import json
from pathlib import Path

from ex_history_archive import atomic_write, utc


def pending(state, job, now):
    return sorted(
        (item for item in state["items"] if item["job"] == job and
         item["status"] in {"READY", "WAITING_TIME"} and
         (not item.get("not_before") or utc(item["not_before"]) <= now)),
        key=lambda item: (-len(item["fixtures"]), item["criterion"]),
    )


def apply_evidence(state, archive, updates):
    """Attach a sealed change once to each explicitly linked item."""
    seal = json.loads((archive / "seal.json").read_bytes())["sha256"]
    items = {item["id"]: item for item in state["items"]}
    changed = []
    for update in updates:
        item = items[update["id"]]
        filename = update["file"]
        supplied = Path(filename)
        if supplied.is_absolute() or ".." in supplied.parts:
            raise ValueError("Evidence must be contained in its archive")
        raw = (archive / filename).read_bytes()
        digest = sha256(raw).hexdigest()
        if seal.get(filename) != digest:
            raise ValueError("Evidence does not match its original seal")
        if digest in item.get("evidence_sha256", []):
            continue
        if update["status"] not in {"READY", "WAITING_TIME", "WAITING_INPUT", "WAITING_AUTHORITY", "VERIFIED"}:
            raise ValueError("Unknown queue status")
        if update.get("not_before"):
            utc(update["not_before"])
        item["evidence_sha256"] = [*item.get("evidence_sha256", []), digest]
        item["last_attempt_at"] = utc(update["observed_at"]).isoformat()
        item["last_source"] = update["source"]
        item["status"] = update["status"]
        item["next_trigger"] = update["next_trigger"]
        item["not_before"] = update.get("not_before")
        changed.append(item["id"])
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, default=Path("records/ex-open-work-queue.json"))
    commands = parser.add_subparsers(dest="command", required=True)
    read = commands.add_parser("pending")
    read.add_argument("job", choices=("daily-v1", "daily-de2", "weekly"))
    read.add_argument("--at", type=utc)
    apply = commands.add_parser("apply")
    apply.add_argument("archive", type=Path)
    apply.add_argument("updates", type=Path)
    args = parser.parse_args()
    state = json.loads(args.state.read_bytes())
    if args.command == "pending":
        result = pending(state, args.job, args.at or datetime.now(UTC))
    else:
        result = apply_evidence(state, args.archive, json.loads(args.updates.read_bytes()))
        if result:
            atomic_write(args.state, (json.dumps(state, ensure_ascii=False, indent=2) + "\n").encode())
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
