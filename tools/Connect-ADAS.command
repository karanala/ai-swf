#!/bin/zsh
set -e
cd "${0:A:h}/.."
/usr/bin/python3 -I -B tools/artifact_agent.py sign-in
uid=$(/usr/bin/python3 -I -B -c 'import json; print(json.load(open(".tn-git/outbound/config.json"))["project"])')
/usr/bin/python3 -I -B tools/artifact_agent.py publish "$uid"
echo "Approved artifact agent started."
