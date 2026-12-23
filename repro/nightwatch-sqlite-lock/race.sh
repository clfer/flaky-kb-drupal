#!/bin/bash
# In the web container: [FAST=1] race.sh ROUNDS OPCACHE(0/1) WAL(0/1). Each round: three parallel installs on one
# new SQLite file, or on one already in WAL mode when WAL is 1. FAST stops each install after 6 s: the lock shows before.
export COLUMNS=2000; cd /var/www/html; D=/tmp/race; mkdir -p $D sites/simpletest; bad=0; badrounds=0
O=""; [ "$2" = 1 ] && { mkdir -p /tmp/opc; O="-d opcache.enable_cli=1 -d opcache.file_cache=/tmp/opc"; }
for i in $(seq $1); do
  rm -rf $D/*; [ "$3" = 1 ] && php -r "(new PDO('sqlite:$D/db.sqlite'))->exec('PRAGMA journal_mode=WAL');"
  p=(); for w in 1 2 3; do ${FAST:+timeout 6} php $O core/scripts/test-site.php install --install-profile nightwatch_testing --base-url http://web --db-url "sqlite://localhost/$D/db.sqlite?module=sqlite" --json >$D/$w.out 2>&1 & p+=($!); done
  n=0; for x in ${p[@]}; do wait $x; r=$?; [ $r -ne 0 ] && [ $r -ne 124 ] && n=$((n+1)); done
  l=$(grep -l 'database is locked' $D/*.out | wc -l); echo "round $i: failed=$n locked=$l"; [ $n -gt 0 ] && { badrounds=$((badrounds+1)); [ $l -eq 0 ] && head -c 400 $D/*.out; }
done; echo "TOTAL rounds=$1 opcache=$2 wal=$3 rounds_failed=$badrounds"
