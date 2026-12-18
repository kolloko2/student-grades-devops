import argparse
import json
import os
from pathlib import Path
import secrets
import subprocess
import time
import uuid

import httpx


def run(*args, **kwargs):
    return subprocess.run(args, check=True, capture_output=True, **kwargs).stdout


def get_auth_headers(base: str) -> dict[str, str]:
    suffix = uuid.uuid4().hex[:8]
    username = f"lc_user_{suffix}"
    password = f"Pass_{suffix}_2026!"
    reg = httpx.post(
        base + "/auth/register",
        json={"username": username, "password": password, "role": "teacher"},
        timeout=10,
    )
    reg.raise_for_status()
    login = httpx.post(
        base + "/auth/login",
        json={"username": username, "password": password},
        timeout=10,
    )
    login.raise_for_status()
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--env-file", default=".env")
    args = parser.parse_args()
    compose = ["docker", "compose", "--env-file", args.env_file]
    marker = "G-" + uuid.uuid4().hex[:10]
    base = "http://127.0.0.1:8080"
    headers = get_auth_headers(base)
    response = httpx.post(
        base + "/groups",
        json={"code": marker, "faculty": "FIT", "admission_year": 2024},
        headers=headers,
        timeout=10,
    )
    response.raise_for_status()
    group_id = response.json()["id"]
    run(*compose, "up", "-d", "--no-deps", "--force-recreate", "--wait", "db", "app")
    run(*compose, "exec", "-T", "nginx", "nginx", "-s", "reload")
    response = httpx.get(base + "/groups", timeout=10)
    response.raise_for_status()
    if not any(row["id"] == group_id and row["code"] == marker for row in response.json()):
        raise SystemExit("Data lost after recreation")
    print("PASS: record preserved after application and database recreation", flush=True)
    app_id = run(*compose, "ps", "-q", "app").decode().strip().splitlines()[0]
    run(*compose, "stop", "-t", "20", "app")
    exit_code = run("docker", "inspect", "--format", "{{.State.ExitCode}}", app_id).decode().strip()
    if exit_code != "0":
        raise SystemExit("Application did not stop gracefully: " + exit_code)
    print("PASS: graceful SIGTERM shutdown, exit code " + exit_code, flush=True)
    run(*compose, "up", "-d", "--no-deps", "--wait", "app")
    run(*compose, "exec", "-T", "nginx", "nginx", "-s", "reload")
    backup = run(*compose, "exec", "-T", "db", "pg_dump", "-U", "grades", "-d", "grades", "-Fc")
    Path("artifacts").mkdir(exist_ok=True)
    Path("artifacts/container.dump").write_bytes(backup)
    name = "grades-restore-check-" + uuid.uuid4().hex[:12]
    env = dict(os.environ, POSTGRES_PASSWORD=secrets.token_hex(24))
    run("docker", "volume", "create", name)
    started = False
    try:
        run(
            "docker",
            "run",
            "-d",
            "--name",
            name,
            "--network",
            "none",
            "-e",
            "POSTGRES_PASSWORD",
            "-e",
            "POSTGRES_USER=grades",
            "-e",
            "POSTGRES_DB=grades",
            "-v",
            name + ":/var/lib/postgresql/data",
            "postgres:16.10-bookworm",
            env=env,
        )
        started = True
        for _ in range(60):
            result = subprocess.run(
                ["docker", "exec", name, "pg_isready", "-U", "grades"], capture_output=True
            )
            if result.returncode == 0:
                break
            time.sleep(1)
        else:
            raise SystemExit("Restore database did not start")
        run(
            "docker",
            "exec",
            "-i",
            name,
            "pg_restore",
            "-U",
            "grades",
            "-d",
            "grades",
            "--no-owner",
            "--exit-on-error",
            input=backup,
        )
        count = (
            run(
                "docker",
                "exec",
                "-i",
                name,
                "psql",
                "-U",
                "grades",
                "-d",
                "grades",
                "-At",
                "-v",
                "marker=" + marker,
                input=b"SELECT count(*) FROM groups WHERE code=:'marker';\n",
            )
            .decode()
            .strip()
        )
        if count != "1":
            raise SystemExit("Restored record missing")
        print("PASS: PostgreSQL backup restored into a new volume", flush=True)
    finally:
        if started:
            run("docker", "stop", name)
            run("docker", "rm", name)
        run("docker", "volume", "rm", name)
    Path("artifacts/container-lifecycle.json").write_text(
        json.dumps(
            {
                "preserved_group_id": group_id,
                "graceful_exit_code": int(exit_code),
                "restored_count": int(count),
            },
            indent=2,
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
