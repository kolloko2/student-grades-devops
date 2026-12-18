#!/bin/bash
set -euo pipefail
sha=${1:?Commit SHA required}
[[ "$sha" =~ ^[0-9a-f]{40}$ ]] || { echo 'Invalid SHA' >&2; exit 1; }
exec 9>/var/lock/grades-deploy.lock
flock -n 9 || { echo 'Deployment already in progress' >&2; exit 1; }
cd /opt/grades-deploy
git fetch origin "$sha"
git switch --detach "$sha"
export APP_IMAGE="127.0.0.1:5000/grades:$sha" APP_VERSION="$sha"
compose=(docker compose --env-file /etc/grades/container.env -f compose.yaml -f compose.registry.yaml)
"${compose[@]}" up -d registry
archive="/srv/grades-releases/$sha/image.tar.gz"
if [[ -f "$archive" ]]; then
    gzip -dc "$archive" | docker load
    docker image inspect "ghcr.io/kolloko2/student-grades-devops:$sha" >/dev/null
    docker tag "ghcr.io/kolloko2/student-grades-devops:$sha" "$APP_IMAGE"
    docker push "$APP_IMAGE"
fi
"${compose[@]}" pull app migrate
"${compose[@]}" up -d --no-build --scale app=2 --wait --wait-timeout 180
"${compose[@]}" up -d --no-deps --force-recreate --wait nginx
/opt/grades/.venv/bin/python scripts/release_check.py http://127.0.0.1:8080 "$sha"
printf '%s\n' "$sha" > /var/lib/grades/deployed-sha
printf 'APP_IMAGE=%s\nAPP_VERSION=%s\n' "$APP_IMAGE" "$APP_VERSION" > /var/lib/grades/release.env
chmod 0644 /var/lib/grades/release.env
echo "Accepted release $sha"
