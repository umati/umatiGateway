#!/bin/bash
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2025 Sebastian Friedl FVA GmbH - interop4x. All rights reserved.
set -euo pipefail

# ASSUMPTION: Docker Compose project is mqtt_test.
CONTAINER="${GATEWAY_CONTAINER:-mqtt_test-gateway-1}"
TIMEOUT="${GATEWAY_START_TIMEOUT:-60}"

echo "Waiting for gateway container ${CONTAINER}..."

deadline=$((SECONDS + TIMEOUT))

while ((SECONDS < deadline)); do
	state=$(docker inspect \
		--format '{{.State.Status}}' \
		"$CONTAINER" 2>/dev/null || true)

	case "$state" in
	running)
		echo "Gateway container is running."
		exit 0
		;;
	exited | dead)
		echo "Gateway container stopped: ${state}"
		docker logs --tail 100 "$CONTAINER" || true
		exit 1
		;;
	esac

	sleep 2
done

echo "Gateway container did not start within ${TIMEOUT}s."
docker logs --tail 100 "$CONTAINER" || true
exit 1
