#!/usr/bin/env bash
# One-time setup for a Brev GPU machine (Ubuntu) used for Unreal work.
# Installs a light desktop, Git LFS and Sunshine, and gives the GPU a virtual
# 1920x1080 screen so the desktop can be streamed to Moonlight.
# First draft: run it on the test session and fix whatever fails.
set -euo pipefail

echo "== 1/4 Desktop and tools"
sudo apt-get update
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y \
  xfce4 xfce4-terminal dbus-x11 xserver-xorg-core x11-xserver-utils \
  git git-lfs unzip ffmpeg curl jq
git lfs install

echo "== 2/4 NVIDIA driver for the X server"
DRIVER_VERSION="$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -n1)"
DRIVER_MAJOR="${DRIVER_VERSION%%.*}"
echo "GPU driver: ${DRIVER_VERSION}"
if ! find /usr/lib /usr/lib64 -name 'nvidia_drv.so' 2>/dev/null | grep -q .; then
  echo "X driver missing, trying xserver-xorg-video-nvidia-${DRIVER_MAJOR}"
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y "xserver-xorg-video-nvidia-${DRIVER_MAJOR}" || {
    echo "Could not install the X driver for driver ${DRIVER_VERSION}. Install the matching NVIDIA X driver by hand, then rerun."
    exit 1
  }
fi

echo "== 3/4 Virtual screen"
# nvidia-smi prints the GPU's address in hex (00000000:00:04.0); Xorg wants decimal (PCI:0:4:0).
PCI_HEX="$(nvidia-smi --query-gpu=pci.bus_id --format=csv,noheader | head -n1)"
BUS_ID="$(python3 -c "
import sys
domain_bus, dev_fn = sys.argv[1].strip().rsplit(':', 1)[0], sys.argv[1].strip().rsplit(':', 1)[1]
bus = domain_bus.split(':')[-1]
dev, fn = dev_fn.split('.')
print(f'PCI:{int(bus, 16)}:{int(dev, 16)}:{int(fn, 16)}')
" "$PCI_HEX")"
echo "GPU address: ${PCI_HEX} -> ${BUS_ID}"
sudo tee /etc/X11/xorg.conf >/dev/null <<EOF
Section "Device"
    Identifier "nvidia"
    Driver "nvidia"
    BusID "${BUS_ID}"
    Option "AllowEmptyInitialConfiguration" "True"
EndSection

Section "Screen"
    Identifier "Screen0"
    Device "nvidia"
    DefaultDepth 24
    Option "UseDisplayDevice" "None"
    SubSection "Display"
        Depth 24
        Virtual 1920 1080
    EndSubSection
EndSection
EOF

echo "== 4/4 Sunshine"
. /etc/os-release
# Newer releases name packages like sunshine_<version>-1+ubuntu24.04_amd64.deb,
# older ones like sunshine-ubuntu-22.04-amd64.deb. Match either.
SUNSHINE_URL="$(curl -fsSL https://api.github.com/repos/LizardByte/Sunshine/releases/latest \
  | jq -r --arg v "${VERSION_ID}" '.assets[].browser_download_url
      | select(test("ubuntu-?" + ($v | gsub("\\."; "\\."))) and test("amd64\\.deb$"))' \
  | head -n1)"
if [ -z "${SUNSHINE_URL}" ]; then
  echo "No Sunshine package found for Ubuntu ${VERSION_ID}. Pick one by hand from https://github.com/LizardByte/Sunshine/releases"
  exit 1
fi
echo "Downloading ${SUNSHINE_URL}"
curl -fL "${SUNSHINE_URL}" -o /tmp/sunshine.deb
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y /tmp/sunshine.deb

echo
echo "Done. Next:"
echo "  1. Download Unreal Engine 5.9 for Linux and run: bash Cloud/install-unreal.sh /path/to/the.zip"
echo "  2. Start a session with: bash Cloud/start-desktop.sh"
