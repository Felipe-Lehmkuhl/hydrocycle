"""Deterministic offline scheduler for independent lights, ventilation and irrigation.

Time is integer minutes on a repeating 24-hour clock, with [start,end)
intervals. This module never toggles real relays.
"""
from dataclasses import dataclass
from math import isfinite
import argparse
import csv
import json
import sys
DAY=1440

def minute(value):
    if not isinstance(value,int) or isinstance(value,bool) or not 0<=value<DAY:
        raise ValueError("minute must be an integer from 0 to 1439")
    return value

def positive_minutes(value):
    if not isinstance(value,int) or isinstance(value,bool) or not 1<=value<=DAY:
        raise ValueError("duration must be an integer from 1 to 1440")
    return value

def parse_time(value):
    parts=value.split(":")
    if len(parts)!=2 or not all(p.isdigit() for p in parts):
        raise ValueError("Use HH:MM")
    h,m=map(int,parts)
    if h>=24 or m>=60: raise ValueError("Use valid HH:MM")
    return h*60+m

def fmt(t): return f"{t//60:02d}:{t%60:02d}"

@dataclass(frozen=True)
class Window:
    start: int
    duration: int
    def __post_init__(self): minute(self.start);positive_minutes(self.duration)
    def active(self,t): return (minute(t)-self.start)%DAY < self.duration

@dataclass(frozen=True)
class Cycle:
    """Pulsed operation, anchored to the start of its daily window."""
    window: Window
    on: int
    period: int
    def __post_init__(self):
        positive_minutes(self.on);positive_minutes(self.period)
        if self.on>self.period: raise ValueError("on duration must not exceed period")
    def active(self,t):
        return self.window.active(t) and (minute(t)-self.window.start)%DAY%self.period<self.on

@dataclass(frozen=True)
class Outputs:
    light: bool
    fan: bool
    pump: bool

@dataclass(frozen=True)
class Plan:
    light: Window
    fan: Cycle
    pump: Cycle
    def at(self,t,reservoir_ok=True):
        """Dry-run: low reservoir cuts only pump; no real sensor is supplied."""
        minute(t)
        if not isinstance(reservoir_ok,bool): raise ValueError("reservoir_ok must be boolean")
        return Outputs(self.light.active(t),self.fan.active(t),reservoir_ok and self.pump.active(t))
    def daily_minutes(self, reservoir_ok=True):
        total={"light":0,"fan":0,"pump":0}
        for t in range(DAY):
            out=self.at(t,reservoir_ok)
            for k in total: total[k]+=int(getattr(out,k))
        return total
    def daily_energy_kwh(self, watts, reservoir_ok=True):
        totals=self.daily_minutes(reservoir_ok)
        if set(watts)!=set(totals): raise ValueError("specify watts for light, fan, and pump")
        if not all(isfinite(v) and v>=0 for v in watts.values()): raise ValueError("watts must be finite and nonnegative")
        individual={k:totals[k]*watts[k]/60/1000 for k in totals}
        return {**individual,"total":sum(individual.values())}
    def transitions(self, reservoir_ok=True):
        """CSV-ready state changes, always including midnight."""
        old=None
        for t in range(DAY):
            state=self.at(t,reservoir_ok)
            if state!=old: yield t,state
            old=state

def load_plan(config):
    """Load a schedule mapping with explicit clock times and minute durations."""
    def window(x): return Window(parse_time(x["start"]),x["duration_min"])
    def cycle(x): return Cycle(window(x),x["on_min"],x["period_min"])
    return Plan(window(config["light"]),cycle(config["fan"]),cycle(config["pump"]))

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("config",help="JSON schedule")
    p.add_argument("--low-reservoir",action="store_true")
    sub=p.add_subparsers(dest="command",required=True)
    sub.add_parser("transitions");a=sub.add_parser("at");a.add_argument("time")
    e=sub.add_parser("summary");e.add_argument("--light-watts",type=float,default=0);e.add_argument("--fan-watts",type=float,default=0);e.add_argument("--pump-watts",type=float,default=0)
    args=p.parse_args(argv)
    try:
        with open(args.config,encoding="utf-8") as f: plan=load_plan(json.load(f))
        ok=not args.low_reservoir
        if args.command=="at": print(json.dumps(plan.at(parse_time(args.time),ok).__dict__))
        elif args.command=="summary":
            print(json.dumps({"minutes":plan.daily_minutes(ok),"energy_kwh":plan.daily_energy_kwh({"light":args.light_watts,"fan":args.fan_watts,"pump":args.pump_watts},ok)},indent=2))
        else:
            writer=csv.writer(sys.stdout);writer.writerow(["time","light","fan","pump"])
            writer.writerows((fmt(t),int(o.light),int(o.fan),int(o.pump)) for t,o in plan.transitions(ok))
    except (ValueError,KeyError,TypeError,OSError) as exc: p.error(str(exc))
    return 0
if __name__=="__main__": raise SystemExit(main())
