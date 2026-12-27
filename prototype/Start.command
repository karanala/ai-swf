#!/bin/zsh
cd "${0:A:h}" || exit 1
if /usr/bin/curl --noproxy '*' -fsS --max-time 3 http://127.0.0.1:19552/sync >/dev/null 2>&1; then
  exec /usr/bin/open http://127.0.0.1:19552/
fi
exec /usr/bin/python3 -I -B local.py
