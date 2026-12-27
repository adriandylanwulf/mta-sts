#!/bin/sh
set -eu
mkdir -p public/.well-known
cp .well-known/mta-sts.txt public/.well-known/mta-sts.txt
cmp .well-known/mta-sts.txt public/.well-known/mta-sts.txt
