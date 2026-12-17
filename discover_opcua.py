"""Read-only OPC UA discovery for DB_Twin; generates the V0.2 JSON config."""
import asyncio
import json
import sys
import traceback
from importlib.metadata import version
from collections import deque
from pathlib import Path
from asyncua import Client, ua

CONFIG = Path(__file__).resolve().with_name('opcua_nodes.json')
TAGS = {
    'level_pct': ('LevelPct', ua.VariantType.Float),
    'motor_rpm': ('MotorRPM', ua.VariantType.Float),
    'inlet_lpm': ('InletLPM', ua.VariantType.Float),
    'outlet_lpm': ('OutletLPM', ua.VariantType.Float),
    'heartbeat': ('Heartbeat', ua.VariantType.Int16),
    'command_pct': ('SpeedCmd', ua.VariantType.Float),
    'setpoint_pct': ('SetpointPct', ua.VariantType.Float),
    'enabled': ('Enable', ua.VariantType.Boolean),
}

def clean(name):
    return name.strip('"')

async def find_db(client):
    queue = deque([(client.nodes.objects, 0)])
    seen = set()
    matches = {}
    while queue:
        node, depth = queue.popleft()
        if node.nodeid in seen or depth > 7:
            continue
        seen.add(node.nodeid)
        for ref in await node.get_children_descriptions():
            name = clean(ref.BrowseName.Name or '')
            if name == 'Server' and ref.NodeId.NamespaceIndex == 0:
                continue
            child = client.get_node(ref.NodeId)
            if name == 'DB_Twin':
                matches[child.nodeid.to_string()] = child
            elif ref.NodeClass == ua.NodeClass.Object:
                queue.append((child, depth + 1))
    if len(matches) != 1:
        raise RuntimeError(f'Expected exactly one DB_Twin; found {list(matches)}. Check the DB name and server interface.')
    return next(iter(matches.values()))

async def main():
    cfg = json.loads(CONFIG.read_text(encoding='utf-8-sig'))
    endpoint = cfg['endpoint']
    print('Python:', sys.version, flush=True)
    print('Executable:', sys.executable, flush=True)
    print('asyncua:', version('asyncua'), flush=True)
    print('Connecting:', endpoint, flush=True)
    async with Client(endpoint, timeout=10) as client:
        print('OPC UA CONNECTED')
        print('Namespaces:', await client.get_namespace_array())
        db = await find_db(client)
        print('DB_Twin:', db.nodeid.to_string())
        children = {}
        for ref in await db.get_children_descriptions():
            children.setdefault(clean(ref.BrowseName.Name or ''), []).append(client.get_node(ref.NodeId))
        nodes = {}
        for key, (name, expected_type) in TAGS.items():
            matches = children.get(name, [])
            if len(matches) != 1:
                raise RuntimeError(f'{name}: expected one node; found {len(matches)}. Available: {list(children)}')
            node = matches[0]
            value = await node.read_value()
            actual_type = await node.read_data_type_as_variant_type()
            if actual_type != expected_type:
                raise RuntimeError(f'{name}: expected {expected_type.name}, found {actual_type.name}')
            nodes[key] = node.nodeid.to_string()
            print(f'{name:14} {actual_type.name:8} {str(value):12} {nodes[key]}')
            access = await node.get_user_access_level()
            if key != 'command_pct' and ua.AccessLevel.CurrentWrite not in access:
                raise RuntimeError(f'{name}: client has no write permission')
        print('ALL 8 TAGS OK (read, type and required write permissions)')
    cfg['nodes'].update(nodes)
    backup = CONFIG.with_suffix('.json.bak')
    if not backup.exists():
        backup.write_bytes(CONFIG.read_bytes())
    CONFIG.write_text(json.dumps(cfg, indent=2) + '\n', encoding='utf-8')
    print('CONFIG SAVED:', CONFIG)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as exc:
        print(f'FAILED: {type(exc).__name__}: {exc}', flush=True)
        traceback.print_exc()
        raise SystemExit(1)
