#!/usr/bin/env bash
# Is this graphics card healthy? Works it hard for a while with Blender's CUDA renderer (no Unreal, no Vulkan)
# and reports any fault the driver logs. Run it at the start of a session, before blaming the level.
#   bash Cloud/gpu-check.sh        # about 90 seconds
#   bash Cloud/gpu-check.sh 300    # longer
set -uo pipefail
SECS="${1:-90}"
PY="${HOME}/workspace/blender-env/bin/python"
faults() { sudo dmesg | grep -c 'NVRM: Xid'; }
nvidia-smi --query-gpu=uuid,driver_version,temperature.gpu,ecc.errors.uncorrected.aggregate.total --format=csv,noheader
B="$(faults)"
cat > /tmp/fh_gpu_check.py <<'PY'
import sys, bpy
secs = float(sys.argv[1])
bpy.ops.wm.read_factory_settings(use_empty=True)
p = bpy.context.preferences.addons["cycles"].preferences
p.compute_device_type = "CUDA"
p.get_devices()
for d in p.devices:
    d.use = d.type == "CUDA"
print("card:", [d.name for d in p.devices if d.use])
bpy.ops.mesh.primitive_grid_add(x_subdivisions=1500, y_subdivisions=1500, size=40)
o = bpy.context.object
t = bpy.data.textures.new("n", "CLOUDS"); t.noise_scale = 1.3; t.noise_depth = 6
m = o.modifiers.new("d", "DISPLACE"); m.texture = t; m.strength = 5
bpy.ops.object.light_add(type="SUN", rotation=(0.9, 0.2, 0.4))
bpy.ops.object.camera_add(location=(0, -26, 14), rotation=(1.1, 0, 0))
s = bpy.context.scene
s.camera = bpy.context.object
s.render.engine = "CYCLES"; s.cycles.device = "GPU"; s.cycles.samples = 100000; s.cycles.time_limit = secs
s.cycles.use_adaptive_sampling = False; s.cycles.use_denoising = False; s.cycles.max_bounces = 24
s.render.resolution_x, s.render.resolution_y = 3840, 2160
s.render.filepath = "/tmp/fh_gpu_check.png"
bpy.ops.render.render(write_still=True)
print("render finished")
PY
( sleep $((SECS / 2 + 12)); echo "half way: $(nvidia-smi --query-gpu=utilization.gpu,memory.used,power.draw,temperature.gpu --format=csv,noheader)" ) &
# Blender's own time limit only stops between batches, so end it from outside. Being stopped is the normal ending.
timeout "$((SECS + 25))" "${PY}" /tmp/fh_gpu_check.py "${SECS}" 2>&1 | grep -E 'card:|finished|rror' | head -5
wait
N=$(( $(faults) - B ))
if [ "${N}" -eq 0 ]; then echo "HEALTHY: ${SECS} seconds of full load, no faults"; else echo "FAULTY: ${N} faults logged"; sudo dmesg | grep 'NVRM: Xid' | tail -4 | cut -c1-170; fi
