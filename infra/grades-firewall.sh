#!/bin/sh
set -eu
iptables-restore --noflush < /etc/iptables/grades.v4
iptables -C INPUT -j GRADES_MANAGED 2>/dev/null || iptables -I INPUT 1 -j GRADES_MANAGED
