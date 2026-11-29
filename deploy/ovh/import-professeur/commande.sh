#!/bin/sh
set -eu
case "${SSH_ORIGINAL_COMMAND:-}" in
    tester|verifier|deposer) ;;
    *) echo "Accès réservé aux brouillons Fidni." >&2; exit 1 ;;
esac
exec /usr/bin/docker exec -i -w /app fidni-backend python -c "$(cat /usr/local/lib/fidni-import/passerelle.py)" "$SSH_ORIGINAL_COMMAND"
