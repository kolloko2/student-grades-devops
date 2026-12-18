#!/bin/bash
set -euo pipefail
ip netns delete probe 2>/dev/null || true
ip link add probe0 link enp0s8 type ipvlan mode l2
ip netns add probe
ip link set probe0 netns probe
trap 'ip netns delete probe 2>/dev/null || true' EXIT
ip netns exec probe ip addr add 192.168.77.99/24 dev probe0
ip netns exec probe ip link set probe0 up
ip netns exec probe ip link set lo up
if ip netns exec probe timeout 3 bash -c 'exec 3<>/dev/tcp/192.168.77.11/5432' 2>/dev/null; then
    echo "FAIL: unauthorized host 192.168.77.99 reached PostgreSQL 5432" >&2
    exit 1
fi
echo "PASS: PostgreSQL 192.168.77.11:5432 denied unauthorized source 192.168.77.99"
