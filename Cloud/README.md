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
4. Run `bash Cloud/download-unreal.sh` and paste the Unreal 5.9.0 link copied from https://www.unrealengine.com/linux (sign in with Epic first, then right-click Download and copy the link address). It downloads about 41 GB straight to the machine and unpacks it.
5. Each session: run `bash Cloud/start-desktop.sh`, then connect from your laptop with Moonlight.
6. The prologue: `bash Cloud/prologue.sh` rebuilds the level and takes a still from every camera; `bash Cloud/unreal-python.sh Scripts/unreal/make_sequence.py` then `bash Cloud/render-opening.sh` make the moving cut (`~/opening.mp4`). Other renders: `bash Cloud/render-sequence.sh` (see the comments at the top of the script).
7. When you finish: download your outputs, then stop the machine in the Brev console.

## Streaming ports

In the instance's Access settings on Brev, open these ports to your own IP address only:

- TCP 47984, 47989, 47990 (Sunshine's web page) and 48010
- UDP 47998 to 48000

## Notes

- `setup-brev.sh` ran cleanly on 23 December 2026. Brev's image has a compute-only driver, so the script adds the graphics libraries Unreal needs.
- **Nanite is off on this machine, on purpose.** On 23 December 2026 every render of the prologue level crashed within about 20 frames. The driver logged "uncorrectable error in the L2 cache" (Xid 48 and 172), which looks like a broken card but wasn't one. What we tried, on the same card:

  | Test | Result |
  | --- | --- |
  | Blender at full power for four minutes | no faults |
  | Unreal with an almost empty scene | no faults |
  | Our level without the buildings | no faults |
  | Our level without the sky, clouds and fog | crash |
  | Only the gates, or only the houses | crash |
  | A plain material on everything | crash |
  | Lumen off, virtual shadows off, or other Nanite options | crash |
  | NVIDIA driver 580 instead of 595 | crash, but the card no longer needs a restart after it |
  | **Nanite off** | **no faults** |

  So Unreal 5.9's Nanite and this card's Linux driver don't work together. We don't know which of the two has the bug. `Config/Linux/LinuxEngine.ini` turns Nanite off for Linux only; Windows keeps it. After an Unreal or driver update, try again with `FH_NANITE=1` for the build and `r.Nanite=1` in the ini.
- **Finding the next crash faster:** `gpu-check.sh` tests the card without Unreal, and `unreal-bisect.sh` renders the level with one part left out at a time.
- `use-driver-580.sh` swaps the NVIDIA driver. Not needed for a normal session, but it saves a restart after each crash.
- **Blurred walls close up?** Unreal can't work out how near our painted stone is, so it loads a small copy to save memory. `build_prologue.py` marks those sheets "never stream" for that reason.
- **Plan sessions in whole hours.** The first day's bill came to exactly two hours for 1 hour 54 minutes of running, so treat a started hour as paid. Prepare everything first (`Scripts/blender/prologue/preview_shots.py` checks every camera for free), start once, fill the hour, and stop a few minutes before the next one begins.
- **Stopping gives the card back.** Brev can only restart the machine when Mumbai has a free L4. On 23 December 2026 it failed four times over 15 minutes ("Start failed", no reason given) and worked on the fifth. Failed starts weren't charged. NVIDIA's documentation says the only other way out is to delete the machine, which loses its disk, so push everything worth keeping before stopping.
- Mumbai L4 machines sometimes fail to start with "internal server error". It costs nothing: create the machine again.
- Brev's `port-forward` command doesn't carry UDP, so streaming needs the ports opened in the console.
