#!/usr/bin/env bash
# Swaps the NVIDIA driver on a Brev machine from 595 to 580, then the machine must be stopped and started.
#
# Why: on 23 December 2026 Unreal 5.9 crashed two different L4 cards within seconds on driver 595.112.07
# (kernel log: Xid 48 and 172, "uncorrectable SRAM error" in the L2 cache; Unreal: VK_ERROR_DEVICE_LOST).
# Other Unreal users on Linux report the same crash on 595 and that 580 stops it. Epic supports 570 and up.
#
#   bash Cloud/use-driver-580.sh --check     # only show what would change
#   bash Cloud/use-driver-580.sh             # do it
set -euo pipefail
NEW=580
KERNEL="$(uname -r)"
export DEBIAN_FRONTEND=noninteractive

# everything that belongs to another driver version, but not the container toolkit
mapfile -t OLD < <(dpkg-query -W -f='${db:Status-Abbrev} ${Package}\n' '*nvidia*' 2>/dev/null \
  | awk '$1 ~ /^i/ {print $2}' | grep -E -- '-[0-9]{3}(-|$)' | grep -v -- "-${NEW}" || true)
WANT=("linux-modules-nvidia-${NEW}-server-open-${KERNEL}" "linux-modules-nvidia-${NEW}-server-open-gcp"
  "nvidia-kernel-common-${NEW}-server" "nvidia-utils-${NEW}-server" "nvidia-compute-utils-${NEW}-server"
  "libnvidia-compute-${NEW}-server" "libnvidia-gl-${NEW}-server" "libnvidia-encode-${NEW}-server"
  "libnvidia-decode-${NEW}-server" "xserver-xorg-video-nvidia-${NEW}-server" libvulkan1 vulkan-tools)

echo "Out: ${OLD[*]:-nothing}"
echo "In:  ${WANT[*]}"
sudo apt-get update -qq
PLAN=(apt-get install -y --no-install-recommends "${WANT[@]}" "${OLD[@]/%/-}")
if [ "${1:-}" = "--check" ]; then
  sudo "${PLAN[@]}" -s | grep -E '^(Inst|Remv|E:)' | cut -c1-120
  exit 0
fi
sudo -E "${PLAN[@]}"
sudo update-initramfs -u -k "${KERNEL}"
echo
sudo /usr/sbin/modinfo -k "${KERNEL}" nvidia | grep -E '^(filename|version)'
echo "Installed. Now stop the machine in the Brev console and start it again; a stop also clears the card."
