"""A* with non-negative operational edges; yield ranks feasible goals."""
import heapq
from dataclasses import dataclass

@dataclass
class Plan:
    route: list[tuple[int,int]]
    goal: tuple[int,int] | None
    distance: float
    water: float
    vibration: float
    risk: float
    expected_spice: float
    score: float
    reason: str

def _astar(world,start,goal,water_budget,weights,mode='balanced'):
    cfg=world.config; move=cfg.move_water
    if start==goal: return [start]
    def edge(p,q):
        c=world.cells[q]; dist=1.; water=move
        if mode=='shortest': return dist
        if mode=='safest': return dist+weights.risk*3*c.risk+weights.vibration*c.vibration
        return dist+weights.water*water+weights.vibration*c.vibration+weights.risk*c.risk
    max_steps=min(max(0,int((water_budget-cfg.harvest_water)//max(move,1e-9))),len(world.cells)-1)
    # Keep only Pareto-optimal (cost, steps) labels at each cell. A label with
    # both greater cost and more steps can never yield a better feasible route.
    labels={0:(start,0,0.0,None)}; active={start:[0]}; serial=0
    frontier=[(abs(start[0]-goal[0])+abs(start[1]-goal[1]),0.0,0)]
    final=None
    while frontier:
        _,g,label_id=heapq.heappop(frontier)
        p,nsteps,stored_cost,parent=labels[label_id]
        if label_id not in active.get(p,[]): continue
        if p==goal:
            final=label_id
            break
        for q in world.neighbors(p):
            ns=nsteps+1
            if ns>max_steps: continue
            nc=g+edge(p,q); ids=active.setdefault(q,[])
            if any(labels[i][2]<=nc+1e-12 and labels[i][1]<=ns for i in ids): continue
            active[q]=[i for i in ids if not (nc<=labels[i][2]+1e-12 and ns<=labels[i][1])]
            serial+=1; labels[serial]=(q,ns,nc,label_id); active[q].append(serial)
            h=abs(q[0]-goal[0])+abs(q[1]-goal[1])
            heapq.heappush(frontier,(nc+h,nc,serial))
    if final is None: return None
    route=[]; cursor=final
    while cursor is not None:
        route.append(labels[cursor][0]); cursor=labels[cursor][3]
    return route[::-1]

def plan(world,weights=None):
    w=weights or world.config.weights; budget=world.water
    goals=sorted((p for p,c in world.cells.items() if c.spice>0 and not c.blocked),key=lambda p:(abs(p[0]-world.position[0])+abs(p[1]-world.position[1]),p))
    candidates=[]
    for goal in goals:
        route=_astar(world,world.position,goal,budget,w)
        if route is None: continue
        water=(len(route)-1)*world.config.move_water+world.config.harvest_water
        if water>budget+1e-9: continue
        risk=sum(world.cells[p].risk for p in route[1:]); vib=sum(world.cells[p].vibration for p in route[1:]); distance=len(route)-1
        spice=min(world.cells[goal].spice,world.config.harvest_rate)
        score=w.distance*distance+w.water*water+w.vibration*vib+w.risk*risk-w.spice*spice
        candidates.append(Plan(route,goal,distance,water,vib,risk,spice,score,f'{distance} moves; {water:.1f} L; {spice:.1f} expected spice; risk cost {risk:.2f}'))
    if not candidates:
        return Plan([],None,0,0,0,0,0,float('inf'),'No spice target is reachable within the remaining water budget. Stop, wait for resupply, or choose a closer target.')
    return min(candidates,key=lambda p:(p.score,p.goal))

def comparison_routes(world):
    w=world.config.weights; options=[]
    goals=sorted((p for p,c in world.cells.items() if c.spice>0 and not c.blocked),key=lambda p:(abs(p[0]-world.position[0])+abs(p[1]-world.position[1]),p))
    for label,mode in [('Shortest','shortest'),('Lowest risk','safest'),('Balanced','balanced')]:
        best=None
        for goal in goals:
            route=_astar(world,world.position,goal,world.water,w,mode)
            if not route: continue
            water=(len(route)-1)*world.config.move_water+world.config.harvest_water
            if water>world.water: continue
            risk=sum(world.cells[p].risk for p in route[1:]); spice=min(world.cells[goal].spice,world.config.harvest_rate)
            metric=(len(route)-1) if mode=='shortest' else risk if mode=='safest' else len(route)-1+w.water*water+w.risk*risk-w.spice*spice
            candidate=(metric,goal,route,water)
            if best is None or candidate<best: best=candidate
        options.append((label,best))
    return options
