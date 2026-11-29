#!/usr/bin/env bash
# À exécuter sur le poste administrateur, avec uniquement la clé publique reçue.
set -euo pipefail
base=$(cd "$(dirname "$0")" && pwd)
keyfile=$(realpath "${1:?Choisir le fichier Acces-Fidni.pub du professeur.}")
key=$(awk 'NF { print $1 " " $2 }' "$keyfile")
[[ "$key" =~ ^ssh-ed25519\ [a-zA-Z0-9+/]+=*$ ]] && ssh-keygen -lf "$keyfile" >/dev/null || { echo "Clé publique Ed25519 attendue." >&2; exit 1; }
. "$base/../../../../contenus/outils/serveur.conf"
ssh -o BatchMode=yes "$FIDNI_SSH" 'sudo install -d -m 755 /usr/local/lib/fidni-import'
for file in passerelle.py commande.sh; do
    mode=644; [[ $file == commande.sh ]] && mode=755
    ssh -o BatchMode=yes "$FIDNI_SSH" "sudo install -m $mode /dev/stdin /usr/local/lib/fidni-import/$file" < "$base/$file"
done
printf 'restrict,command="/usr/local/lib/fidni-import/commande.sh" %s fidni-import-professeur\n' "$key" |
    ssh -o BatchMode=yes "$FIDNI_SSH" 'umask 077; mkdir -p ~/.ssh; cd ~/.ssh; touch authorized_keys; flock authorized_keys sh -c '"'"'IFS= read -r line; grep -qxF "$line" authorized_keys || printf "\n%s\n" "$line" >> authorized_keys'"'"''
echo "Clé autorisée pour tester, vérifier et déposer un brouillon."
