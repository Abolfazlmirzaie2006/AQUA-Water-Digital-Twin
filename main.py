import asyncio, json, os, time, logging, math
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field
from plant import Plant, MockPID

ROOT = Path(__file__).resolve().parent
log = logging.getLogger("uvicorn.error")
MODE = os.getenv('TWIN_MODE', 'mock').lower()
if MODE not in ('mock', 'plc'):
    raise ValueError('TWIN_MODE must be mock or plc')
plant, pid = Plant(), MockPID()
state = dict(mode=MODE, connected=False, setpoint_pct=65., enabled=False,
             valve_pct=35., command_pct=0., error='', **plant.snapshot())
commands = asyncio.Queue(maxsize=32)
DT = .1

async def mock_loop():
    state['connected'] = True
    while True:
        start = time.monotonic()
        state['command_pct'] = pid.step(state['setpoint_pct'],plant.level,
                                        state['enabled'] and plant.level < 98,DT)
        plant.step(state['command_pct'],state['valve_pct'],DT)
        state.update(plant.snapshot())
        await asyncio.sleep(max(0,DT-(time.monotonic()-start)))

async def plc_loop():
    from asyncua import Client, ua
    cfg = json.loads((ROOT/'opcua_nodes.json').read_text(encoding='utf-8-sig'))
    keys = ('level_pct','motor_rpm','inlet_lpm','outlet_lpm','heartbeat',
            'command_pct','setpoint_pct','enabled')
    if any(not cfg['nodes'].get(k) for k in keys):
        state['error'] = 'Configure all OPC UA NodeIds in opcua_nodes.json'
        return
    from opcua_write import write_value_only

    beat = 0
    while True:
        try:
            client = Client(url=cfg['endpoint'], timeout=2)
            client.session_timeout = 30000
            async with client:
                nodes = {k:client.get_node(cfg['nodes'][k]) for k in keys}
                log.info('OPC UA session established: %s', cfg['endpoint'])
                while True:
                    start = time.monotonic()
                    while not commands.empty():
                        key, val = commands.get_nowait()
                        typ = ua.VariantType.Boolean if key=='enabled' else ua.VariantType.Float
                        await write_value_only(nodes[key], val, typ)
                    for key in ('command_pct','setpoint_pct','enabled'):
                        state[key] = await nodes[key].read_value()
                    if not math.isfinite(float(state['command_pct'])):
                        raise ValueError('SpeedCmd is not finite')
                    plant.step(state['command_pct'],state['valve_pct'],DT)
                    state.update(plant.snapshot())
                    for key in ('level_pct','motor_rpm','inlet_lpm','outlet_lpm'):
                        await write_value_only(nodes[key], float(state[key]), ua.VariantType.Float)
                    beat = (beat+1) % 30000
                    await write_value_only(nodes['heartbeat'], beat, ua.VariantType.Int16)
                    if not state['connected']:
                        log.info('OPC UA ONLINE: all cyclic reads and writes succeeded')
                    state.update(connected=True, error='')
                    await asyncio.sleep(max(0,DT-(time.monotonic()-start)))
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            log.warning('OPC UA cycle failed: %s', exc)
            state.update(connected=False, command_pct=0., error=str(exc))
            while not commands.empty():
                commands.get_nowait()
            # Plant coasts down and continues draining while PLC is disconnected.
            for _ in range(10):
                plant.step(0,state['valve_pct'],DT)
                state.update(plant.snapshot())
                await asyncio.sleep(DT)

async def run_loop():
    try:
        await (mock_loop() if MODE=='mock' else plc_loop())
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        log.exception('Simulation loop failed')
        state.update(connected=False,command_pct=0.,error=str(exc))

@asynccontextmanager
async def lifespan(app):
    task=asyncio.create_task(run_loop())
    yield
    task.cancel()
    with suppress(asyncio.CancelledError):
        await task

app = FastAPI(lifespan=lifespan)

@app.get('/')
async def index():
    return FileResponse(ROOT/'web'/'index.html')

@app.get('/favicon.ico', include_in_schema=False)
async def favicon():
    return Response(status_code=204)

@app.get('/api/state')
async def get_state():
    return state.copy()

class Command(BaseModel):
    setpoint_pct: float | None = Field(default=None,ge=0,le=95)
    valve_pct: float | None = Field(default=None,ge=0,le=100)
    enabled: bool | None = None

@app.post('/api/command')
async def command(c: Command):
    values=c.model_dump(exclude_none=True)
    plc_values={k:v for k,v in values.items() if k!='valve_pct'}
    if MODE=='plc' and plc_values:
        if not state['connected']:
            raise HTTPException(503,'PLC disconnected')
        if commands.qsize()+len(plc_values)>commands.maxsize:
            raise HTTPException(503,'Command queue full')
        for k,v in plc_values.items(): commands.put_nowait((k,v))
    else:
        state.update(plc_values)
    if 'valve_pct' in values: state['valve_pct']=values['valve_pct']
    return {'accepted':True}

@app.websocket('/ws')
async def websocket(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            await ws.send_json(state.copy())
            await asyncio.sleep(.2)
    except (WebSocketDisconnect, RuntimeError):
        pass
