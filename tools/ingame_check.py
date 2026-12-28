"""In-game check of CMH Served Dishes (test only, never shipped).

Installs the built jar in the test client profile and the local test server, places every dish of the catalog
(plus the stackable shapes at 1 to 4 portions and one dish in each facing) on a fixed stone platform, and saves a
Minecraft screenshot through the KubeJS probe. Usage:
  python -I tools/ingame_check.py <out.png>
"""
import json, os, re, shutil, socket, subprocess, sys, time, types
from pathlib import Path

ADDON = Path(__file__).resolve().parents[1]
# The pack's test tools: CMH_PACK_DIR, or the CMH Modpack checkout next to the CMH Addons folder.
TOOLS = Path(os.environ.get('CMH_PACK_DIR', ADDON.parents[1] / 'CMH Modpack' / 'CreateMeAHome')) / 'tools'
sys.path.insert(0, str(TOOLS))
import perf_bench as pb  # noqa: E402
sys.stdout.reconfigure(errors='replace')

P, PACK = pb.PROFILE, pb.PACK
SERVER_MODS = PACK / 'test-profiles' / 'server-current' / 'mods'
STACKABLE = {'cookies', 'cupcake', 'sweets', 'cake_slice', 'pie_slice', 'sandwich', 'pastry'}
shot = Path(sys.argv[1])
args = types.SimpleNamespace(rcon_password='cmh-local-benchmark', server_memory=6144)
r = lambda c: pb.rcon(c, args.rcon_password)

jar = ADDON / 'build' / 'libs' / 'cmh-dishes-1.0.0.jar'
try:  # a running test server would not have the new jar
    r('stop'); time.sleep(15)
except OSError:
    pass
for mods in (P / 'mods', SERVER_MODS):
    shutil.copy(jar, mods / jar.name)

dishes = {k: v if isinstance(v, str) else v['shape']  # an entry is a shape, or an object with "shape"
          for k, v in json.loads((ADDON / 'src/main/resources/cmh_dishes/dishes.json').read_text(encoding='utf-8')).items()}
probe = P / 'kubejs/client_scripts/zz_cmh_dishes_probe.js'
shutil.copy(Path(__file__).parent / 'zz_cmh_dishes_probe.js', probe)
klog = P / 'logs/kubejs/client.log'; klog.unlink(missing_ok=True)
opts = P / 'options.txt'; opts_saved = opts.read_text(encoding='utf-8')
opts.write_text(pb.set_option(opts_saved, 'pauseOnLostFocus', 'false'), encoding='utf-8')
# Mods that move the camera on their own while the player stands still.
off = list((P / 'mods').glob('immersivepanoramas-*.jar')) + list((P / 'mods').glob('AFKcamera-*.jar'))
for j in off: j.rename(j.with_name(j.name + '.off'))
pb.start_server(args)
(P / 'logs/latest.log').unlink(missing_ok=True)
subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(PACK / 'scripts/launch-client-direct.ps1'),
                '-ProfileName', P.name, '-Server', '127.0.0.1:25565', '-Width', '1280', '-Height', '720', '-MemoryMb', '6144'],
               capture_output=True, text=True, timeout=120, env={**os.environ, 'CMH_JVM_ARGS': ''})
try:
    deadline = time.time() + 600
    while time.time() < deadline and not (klog.exists() and 'CMHREADY' in klog.read_text(encoding='utf-8', errors='replace')):
        time.sleep(5)
    x, y, z = 0, 86, 1
    keep = os.environ.get('CMH_KEEP_SCENE') == '1'  # second run: check dishes saved in the world, placed before this client joined
    if not keep: r(f'fill {x - 10} {y} {z - 8} {x + 10} {y + 8} {z + 14} air')
    if not keep:
        r(f'fill {x - 10} {y - 1} {z - 8} {x + 10} {y - 1} {z + 14} minecraft:smooth_stone')
        r('kill @e[type=item,distance=..60]'); r('kill @e[type=armor_stand,distance=..60]')
    place = lambda bx, bz, item, n, facing='south': r(f'setblock {bx} {y} {bz} cmh_dishes:dish[facing={facing}]{{Item:{{id:"{item}",Count:{n}b}}}}').strip()
    # Front rows: one item per stackable shape at 1..4 portions, then one dish in each facing.
    seen = {}
    for item, shape in dishes.items():
        if shape in STACKABLE: seen.setdefault(shape, item)
    errors = []
    for i, (shape, item) in enumerate(sorted(seen.items())):
        for n in range(1, 5):
            out = 'Changed the block' if keep else place(x - 9 + i * 2 + (n - 1) % 2, z + (n - 1) // 2, item, n)
            if 'Changed the block' not in out: errors.append((item, n, out))
    for i, facing in enumerate(('north', 'east', 'south', 'west')):
        if not keep: place(x + 6 + i, z, 'candlelight:roastbeef_with_glazed_carrots', 1, facing)
    # Back rows: every dish once, 14 per row.
    for i, item in enumerate(dishes):
        out = 'Changed the block' if keep else place(x - 7 + i % 14, z + 3 + i // 14, item, 1)
        if 'Changed the block' not in out: errors.append((item, 1, out))
    print('placed', len(dishes), 'dishes;', len(errors), 'setblock errors', errors[:5])
    r('time set 6000'); r('weather clear')
    r(f'gamemode spectator {pb.PLAYER}')
    for _ in range(3):
        r(f'tp {pb.PLAYER} {x + 0.5} {y + 7} {z - 5.5} 0 50'); time.sleep(5)
    target = P / 'screenshots/cmh_dishes.png'; target.unlink(missing_ok=True)
    for _ in range(40):
        if target.exists(): break
        time.sleep(3)
    time.sleep(2)
    if target.exists(): shutil.copy(target, shot); print('screenshot ok', shot)
    else: print('no screenshot')
    client_log = (P / 'logs/latest.log').read_text(encoding='utf-8', errors='replace')
    server_log = (SERVER_MODS.parent / 'logs/latest.log').read_text(encoding='utf-8', errors='replace')
    bad = [l for l in client_log.splitlines() + server_log.splitlines()
           if re.search(r'cmh_dishes', l) and re.search(r'WARN|ERROR|Exception', l)]
    print('cmh_dishes warnings/errors:', len(bad)); print('\n'.join(bad[:15]))
finally:
    try: r(f'gamemode survival {pb.PLAYER}')
    except OSError: pass
    pb.stop_client(args.rcon_password)
    probe.unlink(missing_ok=True)
    for j in off: j.with_name(j.name + '.off').rename(j)
    opts.write_text(opts_saved, encoding='utf-8')
