#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
# build.sh  –  Build, tag and push the TE-O11y-synch container image
#
# Usage:
#   ./kubernetes/build.sh <tag>
#
# Examples:
#   ./kubernetes/build.sh 1.0.0
#   ./kubernetes/build.sh latest
#   ./kubernetes/build.sh $(git rev-parse --short HEAD)
# ─────────────────────────────────────────────────────────────────────────────
set -euo pipefail

# ── Config ──────────────────────────────────────────────────────────────────
IMAGE_REPO="ghcr.io/hagen-p/te-o11y-synch"
DOCKERFILE="kubernetes/Dockerfile"
CONTEXT_DIR="."          # build context is always the repo root

# ── Argument check ───────────────────────────────────────────────────────────
if [ $# -lt 1 ]; then
    echo ""
    echo "Usage: $0 <tag>"
    echo ""
    echo "Examples:"
    echo "  $0 1.0.0"
    echo "  $0 latest"
    echo "  $0 \$(git rev-parse --short HEAD)"
    echo ""
    exit 1
fi

TAG="$1"
IMAGE="${IMAGE_REPO}:${TAG}"
BUILD_DATE=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
GIT_COMMIT=$(git rev-parse --short HEAD 2>/dev/null || echo "unknown")

# ── Navigate to repo root regardless of where script is called from ──────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
cd "${REPO_ROOT}"

# ── Summary ──────────────────────────────────────────────────────────────────
echo ""
echo "═══════════════════════════════════════════════════════════"
echo "  TE-O11y-synch  –  Docker Build & Push"
echo "═══════════════════════════════════════════════════════════"
echo "  Image       : ${IMAGE}"
echo "  Tag         : ${TAG}"
echo "  Git commit  : ${GIT_COMMIT}"
echo "  Build date  : ${BUILD_DATE}"
echo "  Dockerfile  : ${DOCKERFILE}"
echo "  Context     : ${REPO_ROOT}"
echo "═══════════════════════════════════════════════════════════"
echo ""

# ── Build ────────────────────────────────────────────────────────────────────
echo "[ 1/3 ]  Building image..."
docker build \
    --file "${DOCKERFILE}" \
    --tag "${IMAGE}" \
    --build-arg IMAGE_VERSION="${TAG}" \
    --build-arg GIT_COMMIT="${GIT_COMMIT}" \
    --build-arg BUILD_DATE="${BUILD_DATE}" \
    "${CONTEXT_DIR}"

echo ""
echo "[ 1/3 ]  Build complete: ${IMAGE}"

# ── Also tag as latest if not already ────────────────────────────────────────
if [ "${TAG}" != "latest" ]; then
    LATEST="${IMAGE_REPO}:latest"
    echo ""
    echo "[ 2/3 ]  Tagging as latest: ${LATEST}"
    docker tag "${IMAGE}" "${LATEST}"
else
    LATEST=""
fi

# ── Push ─────────────────────────────────────────────────────────────────────
echo ""
echo "[ 3/3 ]  Pushing ${IMAGE}..."
docker push "${IMAGE}"

if [ -n "${LATEST}" ]; then
    echo "[ 3/3 ]  Pushing ${LATEST}..."
    docker push "${LATEST}"
fi

echo ""
echo "═══════════════════════════════════════════════════════════"
echo "  Done!"
echo "  Image: ${IMAGE}"
echo ""
echo "  To deploy to Kubernetes:"
echo "    kubectl apply -f kubernetes/o11y_TE-synch.yaml"
echo ""
echo "  Or update just the image in the running deployment:"
echo "    kubectl set image deployment/te-o11y-synch \\"
echo "      te-o11y-synch=${IMAGE} -n te-o11y"
echo "═══════════════════════════════════════════════════════════"
echo ""
