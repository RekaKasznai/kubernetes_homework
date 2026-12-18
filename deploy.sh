#!/usr/bin/env bash
set -euo pipefail

NAMESPACE="${1:-qgsxo3}"
RELEASE_NAME="webapp"
CHART_DIR="./helm/webapp"

echo "=== Ensuring namespace '${NAMESPACE}' exists ==="
kubectl create namespace "${NAMESPACE}" --dry-run=client -o yaml | kubectl apply -f -

echo "=== Validating Helm chart ==="
helm lint "${CHART_DIR}"

echo "=== Deploying Helm release '${RELEASE_NAME}' into namespace '${NAMESPACE}' ==="
helm upgrade --install "${RELEASE_NAME}" "${CHART_DIR}" \
  --namespace "${NAMESPACE}" \
  --wait

echo "=== Deployment status ==="
helm list -n "${NAMESPACE}"
kubectl get all,hpa -n "${NAMESPACE}"