"""Quick database connectivity check for the Book Store backend.

Run from the Backend folder (with the venv active):

    venv\\Scripts\\python check_db.py

It reads DATABASE_URL from file.env and reports whether the database is
reachable. Use the EXTERNAL Database URL from Render:
    Dashboard -> your PostgreSQL database -> Connections -> External Database URL

That URL looks like:
    postgresql://bookstore_rxpj_user:REAL_PASSWORD@dpg-....a.<region>.postgres.render.com:5432/bookstore_rxpj
"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / "file.env"


def load_env(path: Path) -> dict:
    env = {}
    if path.exists():
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            env[key.strip()] = value.strip().strip('"').strip("'")
    return env


def main() -> None:
    env = load_env(ENV_FILE)
    url = env.get("DATABASE_URL", "")

    if not url:
        print("[FAIL] No DATABASE_URL found in file.env")
        return

    if "YOUR_DATABASE_PASSWORD" in url:
        print("[FAIL] DATABASE_URL still contains the placeholder YOUR_DATABASE_PASSWORD.")
        print("        Open file.env and paste the real External Database URL from Render.")
        return

    if not url.startswith("postgresql"):
        print(f"[WARN] URL scheme is '{url.split('://')[0]}' - expected postgresql")
        return

    try:
        from sqlalchemy import create_engine, text

        engine = create_engine(url, connect_args={"connect_timeout": 15})
        with engine.connect() as conn:
            version = conn.execute(text("select version()")).scalar()
            tables = conn.execute(
                text(
                    "select count(*) from information_schema.tables "
                    "where table_schema = 'public'"
                )
            ).scalar()
        print("[OK] Database connection successful.")
        print(f"     PostgreSQL: {version}")
        print(f"     Tables in public schema: {tables}")
    except Exception as exc:  # noqa: BLE001
        print("[FAIL] Could not connect to the database.")
        print(f"       Error: {exc}")
        print()
        print("Common causes:")
        print("  - Using Render's INTERNAL hostname (e.g. dpg-xxx-a). Use the EXTERNAL")
        print("    Database URL instead (Connections -> External Database URL).")
        print("  - Wrong password / placeholder YOUR_DATABASE_PASSWORD.")
        print("  - The free PostgreSQL database expired (Render deletes it after 30 days).")


if __name__ == "__main__":
    main()
