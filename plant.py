"""Illustrative water process: SI units internally, not a calibrated plant."""
from dataclasses import dataclass
from math import sqrt, exp, pi


def clamp(x, lo, hi):
    return max(lo, min(hi, x))

@dataclass
class Plant:
    height: float = 1.2
    rpm: float = 0.0
    inlet: float = 0.0
    outlet: float = 0.0
    spill: float = 0.0
    max_height: float = 2.0
    area: float = pi * 0.5**2

    def step(self, speed_pct, valve_pct, dt):
        # First-order motor/VFD response; rated speed 1450 rpm.
        target = 1450 * clamp(speed_pct, 0, 100) / 100
        self.rpm += (target - self.rpm) * (1 - exp(-dt / 1.5))
        # Pump head curve H = 8*n^2 - R*Q^2 (m); Q in m3/s.
        # Static lift to top inlet: 2 m. Combined hydraulic resistance.
        n = self.rpm / 1450
        self.inlet = sqrt(max(0, 8*n*n - 2) / 160000)
        # Gravity outlet orifice, with effective valve area proportional to opening.
        self.outlet = 0.62 * 0.0012 * clamp(valve_pct, 0, 100)/100 * sqrt(2*9.81*max(0,self.height))
        self.outlet = min(self.outlet, self.height*self.area/dt + self.inlet)
        volume = self.height*self.area + (self.inlet-self.outlet)*dt
        self.spill = max(0, volume-self.max_height*self.area)/dt
        self.height = clamp(volume/self.area, 0, self.max_height)

    @property
    def level(self):
        return 100*self.height/self.max_height

    def snapshot(self):
        return dict(level_pct=self.level, height_m=self.height, motor_rpm=self.rpm,
                    inlet_lpm=self.inlet*60000, outlet_lpm=self.outlet*60000,
                    spill_lpm=self.spill*60000)

class MockPID:
    def __init__(self):
        self.i = 0.0
        self.prev = None

    def step(self, sp, pv, enabled, dt):
        derivative = 0 if self.prev is None else -(pv-self.prev)/dt
        self.prev = pv
        if not enabled:
            self.i = 0
            return 0
        e = sp-pv
        candidate = self.i + 0.12*e*dt
        raw = 2.5*e + candidate + 0.1*derivative
        if 0 <= raw <= 100 or (raw > 100 and e < 0) or (raw < 0 and e > 0):
            self.i = candidate
        return clamp(2.5*e+self.i+0.1*derivative,0,100)
