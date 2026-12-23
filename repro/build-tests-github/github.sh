#!/bin/bash
# Usage, in the web container: github.sh refuse|quota|timeout|open
# Sends the container's GitHub traffic to the stub, or to an address that never answers.
set -e
D=/tmp/github-stub
HERE=$(cd "$(dirname "$0")" && pwd)
case $1 in refuse) IP=127.0.0.2;; quota) IP=127.0.0.3;; timeout) IP=10.255.255.1;; open) IP=;; *) exit 2;; esac
if [ ! -f $D/cert.pem ]; then
  mkdir -p $D
  openssl req -x509 -newkey rsa:2048 -nodes -days 2 -keyout $D/key.pem -out $D/cert.pem -subj /CN=github-stub \
    -addext 'subjectAltName=DNS:github.com,DNS:api.github.com,DNS:codeload.github.com' 2>/dev/null
  cat /etc/ssl/certs/ca-certificates.crt $D/cert.pem > $D/ca.pem
fi
if ! curl -s -o /dev/null --cacert $D/cert.pem --resolve github.com:443:127.0.0.2 https://github.com/; then
  sudo supervisorctl stop nginx >/dev/null || true # it holds port 443; the tests use PHP's own server
  sudo setsid "$(which node)" "$HERE/github-stub.js" $D >$D/stub.out 2>&1 &
  sleep 2
  curl -sS -o /dev/null --cacert $D/cert.pem --resolve github.com:443:127.0.0.2 https://github.com/
fi
sed '/# github-stub/d' /etc/hosts > $D/hosts
[ -z "$IP" ] || echo "$IP github.com api.github.com codeload.github.com # github-stub" >> $D/hosts
sudo sh -c "cat $D/hosts > /etc/hosts"
echo "github: $1"
