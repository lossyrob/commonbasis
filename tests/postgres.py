"""Run the CLI handoff against a disposable, loopback-only PostgreSQL server."""

import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import secrets
import subprocess
import tempfile
import time

from operations import postgres_recovery


START = r"""
set -eu
cd "$(mktemp -d)"
openssl req -x509 -newkey rsa:2048 -nodes -days 1 -subj /CN=SimplexTestCA \
  -keyout ca.key -out /tmp/ca.pem 2>/dev/null
openssl req -newkey rsa:2048 -nodes -subj /CN=localhost \
  -keyout /tmp/server.key -out server.csr 2>/dev/null
echo "subjectAltName=$SIMPLEX_TEST_SAN" > extensions
openssl x509 -req -in server.csr -CA /tmp/ca.pem -CAkey ca.key -CAcreateserial \
  -days 1 -extfile extensions -out /tmp/server.pem
chown postgres:postgres /tmp/server.key
chmod 600 /tmp/server.key
cd /tmp
exec docker-entrypoint.sh postgres -c ssl=on -c ssl_cert_file=/tmp/server.pem -c ssl_key_file=/tmp/server.key
"""


@contextmanager
def disposable_server(*, dns_only=False):
    env = dict(os.environ, POSTGRES_PASSWORD=secrets.token_urlsafe(24))
    env["SIMPLEX_TEST_SAN"] = "DNS:localhost" if dns_only else "DNS:localhost,DNS:simplex-pg,IP:127.0.0.1"
    container = subprocess.check_output([
        "docker", "run", "--rm", "-d", "-e", "POSTGRES_PASSWORD", "-e", "SIMPLEX_TEST_SAN",
        "-p", "127.0.0.1::5432", "postgres:16", "sh", "-c", START,
    ], text=True, env=env).strip()
    try:
        for _ in range(60):
            if subprocess.run(["docker", "exec", container, "pg_isready", "-h", "127.0.0.1"],
                              stdout=subprocess.DEVNULL).returncode == 0:
                break
            time.sleep(0.5)
        else:
            raise RuntimeError("Disposable PostgreSQL did not start")
        # Writers must see the preceding commit after waiting for its lock.
        subprocess.run([
            "docker", "exec", container, "psql", "-U", "postgres", "-c",
            "ALTER DATABASE postgres SET default_transaction_isolation = 'repeatable read'",
        ], check=True, stdout=subprocess.DEVNULL)
        port = subprocess.check_output(["docker", "port", container, "5432/tcp"],
                                       text=True).strip().split(":")[-1]
        with tempfile.TemporaryDirectory() as temp:
            ca = Path(temp) / "ca.pem"
            subprocess.run(["docker", "cp", f"{container}:/tmp/ca.pem", str(ca)], check=True)
            env.update(SIMPLEX_TEST_PG_URL=f"postgresql://postgres@127.0.0.1:{port}/postgres",
                       SIMPLEX_TEST_CA=str(ca), SIMPLEX_PG_PASSWORD=env.pop("POSTGRES_PASSWORD"))
            yield container, env, ca
    finally:
        subprocess.run(["docker", "stop", container], check=True, stdout=subprocess.DEVNULL)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--postgres-only", action="store_true",
                        help="Skip the ordinary handoff tests already run by cargo test.")
    args = parser.parse_args()
    selection = "--ignored" if args.postgres_only else "--include-ignored"
    with disposable_server() as (container, env, ca):
        subprocess.run(["cargo", "test", "--locked", "--test", "handoff", "--", selection],
                       check=True, env=env)
        count = subprocess.check_output([
            "docker", "exec", container, "psql", "-U", "postgres", "-Atc",
            "SELECT count(DISTINCT run_id) FROM simplex_receipt",
        ], text=True)
        if int(count) < 2:
            raise RuntimeError("PostgreSQL handoff did not run")
        postgres_recovery(container, env["SIMPLEX_TEST_PG_URL"], ca, env["SIMPLEX_PG_PASSWORD"])


if __name__ == "__main__":
    main()
