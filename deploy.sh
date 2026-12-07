#!/usr/bin/env bash
set -euo pipefail

: "${LAB_MESSAGE:?Configure the environment secret LAB_MESSAGE}"
[[ "$RELEASE_SHA" =~ ^[a-f0-9]{40}$ ]] || { echo 'Use a full Git SHA.' >&2; exit 2; }
image="ghcr.io/${GITHUB_REPOSITORY,,}:$RELEASE_SHA"
printf '%s' "$REGISTRY_TOKEN" | docker login ghcr.io -u "$GITHUB_ACTOR" --password-stdin
docker pull "$image"
trap 'docker rm -f math-api >/dev/null 2>&1 || true' EXIT
docker run -d --name math-api -p 127.0.0.1:8080:8080 -e DEPLOY_ENV -e RELEASE_SHA -e LAB_MESSAGE "$image"
body=$(curl -fsS --max-time 3 --retry 12 --retry-delay 1 --retry-all-errors http://127.0.0.1:8080/health)
jq -e --arg stage "$DEPLOY_ENV" --arg sha "$RELEASE_SHA" \
  '.status == "ok" and .configured == true and .environment == $stage and .release == $sha' <<< "$body"
printf 'Simulated %s deployment verified at SHA %s\n' "$DEPLOY_ENV" "$RELEASE_SHA"
