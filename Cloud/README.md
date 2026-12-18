# Cloud GPU machine (Brev)

Use a Brev GPU machine for the jobs a modest PC can't do: building MetaHumans, turning voice lines and phone video into face animation, and final renders.

## The machine

- **GPU:** an L4 on Google Cloud in Mumbai (asia-south1): 24 GB of video memory, 32 GB of RAM, 8 CPU cores. It can be stopped and restarted without losing data.
- **Disk:** 300 GB. Unreal on Linux needs 150 to 200 GB free while unpacking.
- **Price checked 18 December 2026:** $1.07 an hour for the machine, plus about $0.06 an hour for the disk, which you keep paying while the machine is stopped.
- **Software:** VM mode with Jupyter. Run the scripts below from a Jupyter terminal or over SSH.

## Steps

1. Create the machine in the Brev console and open a terminal on it.
2. Clone this repo into `/home/ubuntu/workspace` (that folder survives stops).
3. Run `bash Cloud/setup-brev.sh` once. It installs a desktop, Git LFS and Sunshine, and gives the GPU a virtual screen.
4. Download the Linux build of Unreal Engine 5.9 from https://www.unrealengine.com/linux (needs your Epic login), then run `bash Cloud/install-unreal.sh /path/to/the.zip`.
5. Each session: run `bash Cloud/start-desktop.sh`, then connect from your laptop with Moonlight.
6. Renders: `bash Cloud/render-sequence.sh` (see the comments at the top of the script).
7. When you finish: download your outputs, then stop the machine in the Brev console.

## Streaming ports

In the instance's Access settings on Brev, open these ports to your own IP address only:

- TCP 47984, 47989, 47990 (Sunshine's web page) and 48010
- UDP 47998 to 48000

## Notes

- These scripts are a first draft. Run them on the test session first and fix anything that fails.
- Brev's `port-forward` command doesn't carry UDP, so streaming needs the ports opened in the console.
