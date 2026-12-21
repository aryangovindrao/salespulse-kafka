"""One-time local configuration. Works with Windows PowerShell and Python 3.12."""
import csv
from pathlib import Path
import secrets
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
FIELDS = "order_id,city,product,quantity,unit_price_inr,total_inr"
CSV = ROOT / "seed" / "sales.csv"
ENV = ROOT / ".env"


def snapshot():
    # Read only from Phase 10's running PostgreSQL container. No shared data volume.
    result = subprocess.check_output([
        "docker", "ps", "-q", "--filter", "label=com.docker.compose.project=salespulsepg",
        "--filter", "label=com.docker.compose.service=postgres"
    ], text=True).split()
    if len(result) != 1:
        sys.exit("Start the Phase 10 PostgreSQL service first. For a fresh demo use python prepare.py --empty.")
    query = f"COPY (SELECT {FIELDS} FROM sales ORDER BY sequence_id) TO STDOUT WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')"
    return subprocess.check_output([
        "docker", "exec", result[0], "psql", "-X", "-q", "-v", "ON_ERROR_STOP=1",
        "-U", "salespulse", "-d", "salespulse", "-c", query
    ])


def prepare(empty=False):
    if ENV.exists() and CSV.exists():
        print("Already prepared. The frozen snapshot is unchanged. Use docker compose up --build -d.")
        return
    if ENV.exists() or CSV.exists():
        sys.exit("Incomplete setup. Keep the original .env and seed folder together. See README.md.")
    csv_bytes = (FIELDS + "\n").encode() if empty else snapshot()
    if csv_bytes.splitlines()[:1] != [FIELDS.encode()]:
        sys.exit("Unexpected export format. No files created.")
    CSV.parent.mkdir(exist_ok=True)
    with CSV.open("xb") as out:
        out.write(csv_bytes)
    with CSV.open(encoding="utf-8", newline="") as src:
        rows = list(csv.DictReader(src))
    total = sum(int(row["total_inr"]) for row in rows)
    with ENV.open("x", encoding="ascii") as out:
        ENV.chmod(0o600)
        out.write("PULSE_DB_PASSWORD=" + secrets.token_hex(24) + "\n")
    print(f"Snapshot ready: {len(rows)} sales, INR {total:,}. Keep .env and seed/ private.")


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--empty"]):
        sys.exit("Usage: python prepare.py [--empty]")
    prepare("--empty" in sys.argv)
