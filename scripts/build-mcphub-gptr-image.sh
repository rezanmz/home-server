#!/usr/bin/env bash
set -euo pipefail

# renovate: datasource=docker depName=samanhappy/mcphub versioning=semver
readonly MCPHUB_VERSION="1.0.37"
readonly GPTR_MCP_REVISION="63884773685b1f12c7f0d9e283b3d71a5b9b5fda"
readonly GPTR_MCP_SHORT_REVISION="${GPTR_MCP_REVISION:0:12}"
readonly ACTUAL_MCP_REVISION="9c64ad232448b47146a2e35f7ffaa6eefeb816bb"
readonly ACTUAL_MCP_SHORT_REVISION="${ACTUAL_MCP_REVISION:0:12}"
readonly GCLOUD_MCP_VERSION="0.5.3"
readonly MCP_ARR_VERSION="1.7.3"
readonly NAVIDROME_MCP_VERSION="2.3.0"
readonly AUDIOBOOKSHELF_MCP_VERSION="1.0.1"
# Coupled to the actual-server release line; must equal the server tag
# (scripts/ci/test_actual_coupling_contract.py enforces the Dockerfile ARG).
readonly ACTUAL_API_VERSION="26.12.0"
readonly IMAGE_NAMESPACE="${MCPHUB_IMAGE_NAMESPACE:-ghcr.io/rezanmz}"
readonly IMAGE_NAME="mcphub-gptr"
readonly IMAGE_TAG="${MCPHUB_VERSION}-${GPTR_MCP_SHORT_REVISION}-actual-${ACTUAL_MCP_SHORT_REVISION}-assistant-suite-15"
readonly BUILDER="${MCPHUB_BUILDX_BUILDER:-mcphub-gptr-builder}"
readonly PLATFORMS="${MCPHUB_PLATFORMS:-linux/amd64,linux/arm64}"

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
context="${repo_root}/images/mcphub-gptr"

if ! docker buildx inspect "$BUILDER" >/dev/null 2>&1; then
  docker buildx create --name "$BUILDER" --driver docker-container
fi
docker buildx use "$BUILDER"
docker buildx inspect --bootstrap >/dev/null

docker buildx build \
  --platform "$PLATFORMS" \
  --file "$context/Dockerfile" \
  --tag "${IMAGE_NAMESPACE}/${IMAGE_NAME}:${IMAGE_TAG}" \
  --build-arg "MCPHUB_VERSION=${MCPHUB_VERSION}" \
  --build-arg "ACTUAL_API_VERSION=${ACTUAL_API_VERSION}" \
  --label "org.opencontainers.image.source=https://github.com/rezanmz/home-server" \
  --provenance=mode=max \
  --sbom=true \
  --push \
  "$context"

docker buildx imagetools inspect \
  "${IMAGE_NAMESPACE}/${IMAGE_NAME}:${IMAGE_TAG}" \
  --format '{{json .Manifest.Digest}}'
