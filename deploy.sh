#!/usr/bin/env bash
# Deploys public/ to https://guzerchuk.site/demo/oskar/
exec "$(dirname "$0")/../deploy.sh" oskar "$@"
