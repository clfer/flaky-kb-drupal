#!/bin/bash
# Usage, in the web container: run.sh <label> <test file> [phpunit options]
# Runs one test with an empty Composer cache, as in a CI job, and counts the archives it downloaded.
export SSL_CERT_FILE=/tmp/github-stub/ca.pem COMPOSER_CACHE_DIR=/tmp/run-$1/cache COMPOSER_ROOT_VERSION=dev-main
rm -rf /tmp/run-$1; mkdir -p $COMPOSER_CACHE_DIR
L=$1; T=$2; shift 2; S=$(date +%s)
vendor/bin/phpunit -c core/phpunit.xml.dist "$T" "$@" > /tmp/run-$L/out.txt 2>&1; R=$?
echo "$L: exit $R, $(($(date +%s) - S)) s, $(find $COMPOSER_CACHE_DIR/files -name '*.zip' 2>/dev/null | wc -l) archives | $(grep -E '^(OK|Tests:)' /tmp/run-$L/out.txt | tail -1)"
