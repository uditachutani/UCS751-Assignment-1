"""UCS751 Assignment 1 -- Udita Chutani (102303581).

Python 3.10+, standard library only. Run: python solution.py
All input data are fixed by the assignment; no sampled results are invented.
"""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def queue_simulation():
    iats = [0, 3, 2, 5, 1, 4, 6, 2]
    services = [4, 5, 3, 2, 6, 3, 4, 3]
    rows, arrival, previous_end = [], 0, 0
    for i, (iat, service) in enumerate(zip(iats, services), 1):
        arrival += iat
        start = max(arrival, previous_end)
        end = start + service
        rows.append(dict(customer=i, iat=iat if i > 1 else "-", service=service,
                         arrival=arrival, start=start, end=end,
                         wait=start-arrival, system=end-arrival,
                         idle=max(0, arrival-previous_end)))
        previous_end = end
    horizon = rows[-1]["end"]
    # Independent event-area calculation: queue length counts waiting customers,
    # excludes the customer in service, and is constant between distinct events.
    events = sorted({0, horizon} | {r[k] for r in rows for k in ("arrival", "start", "end")})
    area_rows = []
    for left, right in zip(events, events[1:]):
        q = sum(r["arrival"] <= left < r["start"] for r in rows)
        area_rows.append(dict(start=left, end=right, queue_length=q, area=q*(right-left)))
    area = sum(r["area"] for r in area_rows)
    assert area == sum(r["wait"] for r in rows)
    assert sum(services) + sum(r["idle"] for r in rows) == horizon
    return rows, area_rows, dict(
        total_wait=sum(r["wait"] for r in rows),
        average_wait=sum(r["wait"] for r in rows)/len(rows),
        probability_wait=sum(r["wait"] > 0 for r in rows)/len(rows),
        average_system=sum(r["system"] for r in rows)/len(rows),
        horizon=horizon, utilization=sum(services)/horizon,
        queue_area=area, time_average_queue=area/horizon)


def lcg_and_ks():
    x, states = 3, []
    for _ in range(16):
        x = (9*x+5) % 16
        states.append(x)
    assert len(set(states)) == 16 and states[-1] == 3
    lcg = [dict(n=i+1, X=x, R=x/16) for i, x in enumerate(states[:8])]
    ordered = sorted(r["R"] for r in lcg[:5])
    ks = [dict(i=i, R=r, i_over_n=i/5, previous_over_n=(i-1)/5,
               D_plus=i/5-r, D_minus=r-(i-1)/5)
          for i, r in enumerate(ordered, 1)]
    dp = max(r["D_plus"] for r in ks)
    dm = max(r["D_minus"] for r in ks)
    return lcg, ks, dict(period=16, D_plus=dp, D_minus=dm, D=max(dp, dm),
                         critical=0.565, reject=max(dp, dm) > 0.565)


def petri_net():
    # Place order: A_ready, A_critical, B_ready, B_critical, mutex.
    # Transition order: enter_A, exit_A, enter_B, exit_B.
    inputs = [(0, 4), (1,), (2, 4), (3,)]
    outputs = [(1,), (0, 4), (3,), (2, 4)]
    matrix = [[int(p in outputs[t])-int(p in inputs[t]) for t in range(4)]
              for p in range(5)]
    invariant = [0, 1, 0, 1, 1]
    assert all(sum(invariant[p]*matrix[p][t] for p in range(5)) == 0 for t in range(4))
    initial = (1, 0, 1, 0, 1)
    seen, pending = {initial}, [initial]
    while pending:
        marking = pending.pop()
        assert marking[1]+marking[3]+marking[4] == 1
        for t in range(4):
            if all(marking[p] >= 1 for p in inputs[t]):
                nxt = tuple(marking[p]+matrix[p][t] for p in range(5))
                if nxt not in seen:
                    seen.add(nxt)
                    pending.append(nxt)
    return dict(incidence_matrix=matrix, reachable_markings=sorted(seen))


def rule90():
    states = [[0, 0, 0, 0, 1, 0, 0, 0, 0]]
    for _ in range(3):
        old = states[-1]
        states.append([old[(i-1) % 9] ^ old[(i+1) % 9] for i in range(9)])
    return states


def write_csv(name, rows):
    with (ROOT / "results" / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    (ROOT / "results").mkdir(exist_ok=True)
    queue, areas, queue_metrics = queue_simulation()
    lcg, ks, ks_metrics = lcg_and_ks()
    required = math.ceil((1.96*620/80)**2)
    assert 1.96*620/math.sqrt(required) <= 80 < 1.96*620/math.sqrt(required-1)
    result = dict(queue=queue_metrics, lcg_ks=ks_metrics,
                  exponential=[-5*math.log1p(-u) for u in (0.20, 0.75, 0.40)],
                  mixture_service=-10*math.log1p(-0.15),
                  rejection=dict(c=3, acceptance_probability=1/3, expected_uniforms=6),
                  petri=petri_net(), rule90=rule90(),
                  precision=dict(unrounded_n=(1.96*620/80)**2, total_runs=required,
                                 additional_runs=required-40))
    for name, rows in [("queue.csv", queue), ("queue_area.csv", areas),
                       ("lcg.csv", lcg), ("ks.csv", ks)]:
        write_csv(name, rows)
    write_csv("rule90.csv", [dict(t=t, **{f"cell_{i}": x for i, x in enumerate(row)})
                            for t, row in enumerate(result["rule90"])])
    (ROOT / "results" / "summary.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    print("All conservation, period, invariant, and precision checks passed.")


if __name__ == "__main__":
    main()
