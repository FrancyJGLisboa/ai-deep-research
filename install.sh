#!/usr/bin/env bash
# Thin wrapper — delegates to the cross-platform Python installer.
exec python3 "$(dirname "$0")/install.py" "$@"
