"""swarm_sim.py - 수업용 가상 군집 모듈 ('AI 드론 지능형 제어' 군집 비행 부록)

코드론에듀 라이브러리의 군집 기능(codrone_edu.swarm)과 사용법을 똑같이 맞춘 가상 군집이다.
가상 드론(drone_sim, pip install codrone-sim) 여러 대를 한 줄로 세워 놓고 함께 날린다.

    from swarm_sim import *            # 가상 군집
    from codrone_edu.swarm import *    # 실기체 군집 (이 줄로 바꾸면 된다)

진짜 라이브러리와 같은 것
    Swarm(enable_color=True, enable_print=True, enable_pause=True)
    swarm.connect(), swarm.close()
    swarm.takeoff() 처럼 Drone 함수를 바로 부르면 모든 드론이 함께 실행하고, 결과를 리스트로 돌려준다
    swarm[0].turn_left(), swarm[1:3].land() 처럼 번호와 구간으로 일부 드론만 부른다
    swarm.run_drone(번호, "함수 이름", 인자...), swarm.all_drones("함수 이름", 인자...)
    Sequence(번호).add("함수 이름", 인자...), Sync(순서1, 순서2, ...), swarm.run(sync, type, delay, order)
    run()의 결과는 [단계][드론] 모양의 2차원 리스트다

가상 군집에만 있는 기능(모두 sim_ 이 붙어 있다. 실기체로 옮길 때 지운다)
    swarm.sim_set_drones(3, gap=100)   connect() 전에 드론 수와 간격(cm)을 정한다. 기본은 3대, 100 cm
    swarm.sim_set_wind(풍속)           모든 드론에 같은 바람(m/s)
    swarm.sim_log                      모든 드론의 비행 기록(드론 번호와 군집 좌표 포함)
    swarm.sim_save_log("파일.csv")     기록을 CSV로 저장

좌표: 0번 드론이 이륙한 곳이 원점이다. 드론들은 같은 방향(앞 = +x)을 보고 왼쪽(+y)으로 gap만큼씩
떨어져 선다. 기록의 x, y는 이 공통 좌표계의 값이다. 시간은 가상 시계(초)이며 실제로 기다리지 않는다.
"""
import csv
from drone_sim import Drone, Note, ModeFlight, DroneError, NotConnectedError, LowBatteryError

__all__ = ["Swarm", "Sequence", "Sync", "Drone", "Note", "ModeFlight",
           "InvalidSyncError", "InvalidOrderError"]


class InvalidSyncError(Exception):
    """연결된 드론보다 많은 드론에 순서를 맡겼을 때 (실기체 라이브러리와 같은 이름)"""


class InvalidOrderError(Exception):
    """order의 길이가 가장 긴 순서보다 길 때 (실기체 라이브러리와 같은 이름)"""


_LED_NAMES = ['red', 'blue', 'orange', 'yellow', 'green', 'light blue', 'purple', 'pink', 'white', 'black']
_LED_RGB = [[255, 0, 0], [25, 116, 210], [255, 140, 0], [255, 255, 0], [0, 255, 0], [172, 229, 238],
            [255, 0, 255], [255, 192, 203], [255, 255, 255], [0, 0, 0]]


class Swarm:
    def __init__(self, enable_color=True, enable_print=True, enable_pause=True):
        self._enable_color = enable_color
        self._enable_print = enable_print
        self._enable_pause = enable_pause
        self._n = 3
        self._gap = 100.0
        self._wind = 0.0
        self._drones = []
        self._starts = []
        self._clock = 0.0

    # ───────── 가상 군집 전용 ─────────
    def sim_set_drones(self, num_drones=3, gap=100):
        """connect() 전에 부른다. 드론 수(1~10)와 옆 간격(cm)을 정한다."""
        if self._drones:
            print("[가상 군집] connect() 뒤에는 드론 수를 바꿀 수 없습니다.")
            return
        self._n = max(1, min(10, int(num_drones)))
        self._gap = float(gap)

    def sim_set_wind(self, speed):
        self._wind = float(speed)
        for d in self._drones:
            d.sim_set_wind(speed)

    @property
    def sim_log(self):
        rows = []
        for i, d in enumerate(self._drones):
            x0, y0 = self._starts[i]
            for r in d.sim_log:
                row = {"시간": r["시간"], "드론": i, "동작": r["동작"],
                       "x": round(x0 + r["x"], 1), "y": round(y0 + r["y"], 1), "z": r["z"],
                       "방향": r["방향"], "배터리": r["배터리"]}
                rows.append(row)
        rows.sort(key=lambda r: (r["시간"], r["드론"]))
        return rows

    def sim_save_log(self, filename="swarm_log.csv"):
        rows = self.sim_log
        with open(filename, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f"[가상 군집] 기록 {len(rows)}줄을 {filename}에 저장했습니다.")

    # ───────── 연결 ─────────
    def connect(self):
        self._drones = [Drone(verbose=False, seed=i + 1, wind=self._wind) for i in range(self._n)]
        self._starts = [(0.0, i * self._gap) for i in range(self._n)]
        for i, d in enumerate(self._drones):
            d.pair()
            if self._enable_color:
                d.set_drone_LED(*_LED_RGB[i], 255)
                d.set_controller_LED(*_LED_RGB[i], 255)
        print(f"[가상 군집] 드론 {self._n}대에 연결했습니다. 옆 간격 {self._gap:g} cm")
        if self._enable_print and self._enable_color:
            print()
            for i in range(self._n):
                print(f"Drone {i} at port 가상-{i}: {_LED_NAMES[i]}")
        if self._enable_pause:
            input("Press Enter to start swarm...")

    def close(self):
        for d in self._drones:
            d.close()
        print("[가상 군집] 모든 연결을 닫았습니다.")

    disconnect = close

    def get_drones(self):
        return self._drones

    def print(self, format="raw"):
        if format == "readable":
            lines = ["Swarm"] + [f"\tDrone {i} at port 가상-{i}" + (f": {_LED_NAMES[i]}" if self._enable_color else "")
                                 for i in range(len(self._drones))]
            print("\n".join(lines))
        else:
            print("Swarm\n" + str(self._drones))

    # ───────── 시계 맞추기 ─────────
    def _wait_until(self, i, t):
        """i번 드론이 t초까지 제자리에서 기다리게 한다(날고 있으면 정지 비행)."""
        d = self._drones[i]
        gap = t - d._t
        if gap > 1e-9:
            if d._flying:
                d.hover(gap)
            d._t = t

    def _sync_all(self):
        self._clock = max([self._clock] + [d._t for d in self._drones])
        for i in range(len(self._drones)):
            self._wait_until(i, self._clock)

    def _call(self, i, name, args, kwargs):
        method = getattr(self._drones[i], name, None)
        if not callable(method):
            print("Method ", name, " not found")
            return None
        return method(*args, **kwargs)

    # ───────── 모든 드론 / 일부 드론 ─────────
    def all_drones(self, method_name, *args, **kwargs):
        return self._run_on(list(range(len(self._drones))), method_name, args, kwargs)

    def _run_on(self, indexes, name, args, kwargs):
        self._sync_all()
        results = [self._call(i, name, args, kwargs) for i in indexes]
        self._sync_all()                      # 가장 늦게 끝난 드론을 다른 드론이 기다린다
        return results

    def one_drone(self, index, method_name, *args, **kwargs):
        return self._run_on([index], method_name, args, kwargs)[0]

    def run_drone(self, index, method_name, *args, **kwargs):
        return self.one_drone(index, method_name, *args, **kwargs)

    def __getattr__(self, item):
        if item.startswith("_"):
            raise AttributeError(item)

        def call_method(*args, **kwargs):
            return self.all_drones(item, *args, **kwargs)
        return call_method

    def __getitem__(self, subscript):
        idx = list(range(len(self._drones)))[subscript]
        return _Fragment(self, idx if isinstance(idx, list) else [idx])

    # ───────── 순서 실행 ─────────
    def run(self, sync_obj, type="parallel", delay=None, order=None):
        tasks = sync_obj.get_sync()
        num_synced = len(tasks)
        max_steps = sync_obj.get_max_num_steps()
        if num_synced > len(self._drones):
            self.all_drones("land")
            raise InvalidSyncError('Number of drones required for sync is higher than number of drones connected!')
        if order is not None and len(order) > max_steps:
            self.all_drones("land")
            raise InvalidOrderError(f'len(order) ({len(order)}) is greater than the max number of tasks in sync ({max_steps} task(s))')

        self._sync_all()
        if type == "sequential" and num_synced > 1:
            delay = 0 if delay is None else delay
            if order is None:
                order = [list(range(num_synced)) for _ in range(max_steps)]
            out = []
            for step in range(len(order)):
                row = []
                for i in order[step]:
                    self._wait_until(i, self._clock)
                    if step < len(tasks[i]):
                        name, args, kwargs = tasks[i][step]
                    else:
                        name, args, kwargs = "reset_move_values", (), {}
                    row.append(self._call(i, name, args, kwargs))
                    self._clock = self._drones[i]._t + delay     # 다음 드론은 이 드론이 끝난 뒤에 움직인다
                out.append(row)
            self._sync_all()
            return out

        # parallel: 드론마다 자기 순서를 따로 끝까지 실행한다(단계마다 서로 기다리지 않는다)
        start = self._clock
        per_drone = []
        for i, commands in tasks.items():
            self._wait_until(i, start)
            vals = [self._call(i, n, a, k) for n, a, k in commands]
            self._call(i, "reset_move_values", (), {})
            vals += [None] * (max_steps - len(commands))
            per_drone.append(vals)
        self._sync_all()
        return [list(r) for r in zip(*per_drone)]


class _Fragment:
    """swarm[0], swarm[1:3] 처럼 일부 드론만 고를 때 만들어진다."""

    def __init__(self, swarm, indexes):
        self._swarm = swarm
        self._idx = indexes

    def __getattr__(self, item):
        if item.startswith("_"):
            raise AttributeError(item)

        def call_method(*args, **kwargs):
            return self._swarm._run_on(self._idx, item, args, kwargs)
        return call_method

    def __getitem__(self, subscript):
        idx = self._idx[subscript]
        return _Fragment(self._swarm, idx if isinstance(idx, list) else [idx])


class Sequence:
    def __init__(self, index):
        self.index = index
        self._sequence = {index: []}

    def add(self, method_name, *args, **kwargs):
        self._sequence[self.index].append([method_name, args, kwargs])

    def get_sequence(self):
        return self._sequence

    def print(self, format="raw"):
        if format == "readable":
            print(f"Drone {self.index}\n" + "\n".join(f"\t- {_fmt(c)}" for c in self._sequence[self.index]))
        else:
            print(self._sequence)


class Sync:
    def __init__(self, *sequences):
        self._sync = {}
        for s in sequences:
            self.add(s)

    def add(self, sequence_obj):
        for index, methods in sequence_obj.get_sequence().items():
            self._sync.setdefault(index, []).extend(methods)

    def get_sync(self):
        return self._sync

    def get_size(self):
        return len(self._sync)

    def get_max_num_steps(self):
        return max((len(v) for v in self._sync.values()), default=0)

    def print(self, format="raw"):
        if format == "readable":
            print("\n".join(f"Drone {i}\n" + "\n".join(f"\t- {_fmt(c)}" for c in cmds)
                            for i, cmds in self._sync.items()))
        else:
            print(self._sync)


def _fmt(command):
    name, args, kwargs = command
    parts = [str(a) for a in args] + [f"{k}={v}" for k, v in kwargs.items()]
    return f"{name}({', '.join(parts)})"
