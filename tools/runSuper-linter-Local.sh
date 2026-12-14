#!/bin/bash

# Get the current directory
REPO_DIR=$(pwd)
echo "$REPO_DIR"

# Pull latest image
docker pull ghcr.io/super-linter/super-linter:latest

# Run the Docker container with the specified environment variables and volume mount
docker run \
	-e FILTER_REGEX_EXCLUDE='.*/wwwroot/.*' \
	-e IGNORE_GITIGNORED_FILES=true \
	-e LOG_LEVEL=INFO \
	-e DEFAULT_BRANCH=develop \
	-e RUN_LOCAL=true \
	-e VALIDATE_CHECKOV=false \
	-e VALIDATE_PYTHON_RUFF=false \
	-e VALIDATE_PYTHON_RUFF_FORMAT=false \
	-e VALIDATE_GIT_COMMITLINT=false \
	-e FIX_PYTHON_BLACK=true \
	-e FIX_SHELL_SHFMT=true \
	-e VALIDATE_GITHUB_ACTIONS_ZIZMOR=false \
	-e VALIDATE_BIOME_FORMAT=false \
	-e VALIDATE_BIOME_LINT=false \
	-e VALIDATE_TRIVY=false \
	-v "$REPO_DIR:/tmp/lint" -it --rm ghcr.io/super-linter/super-linter:latest

#	-e VALIDATE_ALL_CODEBASE=false \
