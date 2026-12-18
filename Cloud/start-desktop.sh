#!/usr/bin/env bash
# Starts the virtual screen, the desktop and Sunshine for a work session.
# Then connect from your laptop with Moonlight.
set -euo pipefail

if ! pgrep -x Xorg >/dev/null; then
  echo "Starting the virtual screen"
  # -nolisten tcp keeps the screen reachable only from this machine.
  sudo nohup Xorg :0 -config /etc/X11/xorg.conf -ac -nolisten tcp >/tmp/xorg.log 2>&1 &
  sleep 3
fi

export DISPLAY=:0

if ! pgrep -x xfce4-session >/dev/null; then
  echo "Starting the desktop"
  nohup dbus-launch startxfce4 >/tmp/xfce.log 2>&1 &
  sleep 3
fi

if ! pgrep -x sunshine >/dev/null; then
  echo "Starting Sunshine"
  nohup sunshine >/tmp/sunshine.log 2>&1 &
  sleep 2
fi

PUBLIC_IP="$(curl -fsS ifconfig.me || echo '<this machine IP>')"
echo
echo "Ready."
echo "  Sunshine settings page: https://${PUBLIC_IP}:47990 (set a username and password on first visit)"
echo "  In Moonlight on your laptop, add the PC by IP: ${PUBLIC_IP}, then enter the PIN on Sunshine's page."
echo "  Logs: /tmp/xorg.log, /tmp/xfce.log, /tmp/sunshine.log"
