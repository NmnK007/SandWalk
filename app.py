from pathlib import Path
import uuid

import streamlit as st

from src.sandwalk.planner import comparison_routes
from src.sandwalk.simulation import Mission

st.set_page_config(page_title='SANDWALK | Arrakis Pulse', page_icon='◈', layout='wide')
st.markdown('''
<style>
:root {
  --sand: #efc77f;
  --sand-soft: #cda56a;
  --ink: #0b1116;
  --panel: #141e25;
  --panel-raised: #1b2831;
  --line: #2b3b45;
  --muted: #9ba9af;
  --mint: #9ad1b4;
}
.stApp {
  background:
    radial-gradient(ellipse at 78% -12%, rgba(194,139,72,.16), transparent 42%),
    radial-gradient(ellipse at 0% 30%, rgba(53,92,103,.13), transparent 38%),
    var(--ink);
  color: #f0eee8;
}
.block-container {max-width: 1560px; padding-top: 2rem; padding-bottom: 2.5rem;}
[data-testid="stMetric"] {
  background: linear-gradient(145deg, #1b2831, #131c22);
  border: 1px solid var(--line); border-radius: 13px;
  padding: 15px 17px; min-height: 112px;
  box-shadow: 0 8px 26px rgba(0,0,0,.14);
}
[data-testid="stMetricLabel"] {color: var(--muted); font-size: .82rem; letter-spacing: .035em;}
[data-testid="stMetricValue"] {color: var(--sand); font-weight: 680;}
[data-testid="stMetricDelta"] {font-size: .78rem;}
.stButton button {
  border-radius: 9px; border: 1px solid #394b55;
  min-height: 2.65rem; font-weight: 620;
  transition: border-color .16s ease, transform .16s ease, background .16s ease;
}
.stButton button:hover {border-color: var(--sand); transform: translateY(-1px);}
[data-testid="stVerticalBlockBorderWrapper"] {
  background: rgba(20,30,37,.72); border-color: var(--line); border-radius: 15px;
}
[data-baseweb="tab-list"] {gap: 8px; border-bottom-color: var(--line);}
[data-baseweb="tab"] {border-radius: 8px 8px 0 0; padding-inline: 14px;}
[data-baseweb="tab-highlight"] {background: var(--sand);}
[data-testid="stDataFrame"] {border: 1px solid var(--line); border-radius: 10px; overflow: hidden;}
.sw-brand {display:flex; align-items:center; gap:14px; margin: 0 0 1.4rem;}
.sw-mark {display:grid; place-items:center; width:48px; height:48px; border:1px solid #8e7048;
  border-radius:14px; color:var(--sand); background:linear-gradient(145deg,#382c1e,#172229);
  font-size:1.25rem; box-shadow: inset 0 0 18px rgba(239,199,127,.07);}
.sw-kicker {color:var(--sand-soft); font-size:.72rem; font-weight:750; letter-spacing:.19em; text-transform:uppercase;}
.sw-title {font-size:2.05rem; letter-spacing:.10em; font-weight:760; line-height:1.05; color:#f3eee3;}
.sw-subtitle {color:var(--muted); font-size:.94rem; margin-top:6px;}
.sw-live {margin-left:auto; align-self:flex-start; padding:6px 10px; border-radius:999px;
  color:var(--mint); border:1px solid rgba(154,209,180,.25); background:rgba(50,100,75,.13);
  font-size:.69rem; font-weight:750; letter-spacing:.08em; white-space:nowrap;}
.sw-section-kicker {color:var(--sand-soft); font-size:.69rem; font-weight:750; letter-spacing:.14em; text-transform:uppercase; margin:0 0 .4rem;}
.sw-panel-note {color:var(--muted); font-size:.82rem; line-height:1.45;}
.sw-route {display:flex; justify-content:space-between; gap:10px; padding:10px 11px; margin:6px 0;
  border:1px solid var(--line); border-radius:9px; background:#111a20; font-size:.82rem;}
.sw-route strong {color:#eee8dc; font-weight:650;}
.sw-route span {color:var(--muted); text-align:right;}
.sw-route.selected {border-color:#8e7048; background:linear-gradient(90deg,rgba(239,199,127,.10),rgba(17,26,32,.92));}
.sw-route.selected strong {color:var(--sand);}
.terrain-wrap {padding:13px; border:1px solid var(--line); border-radius:14px;
  background:linear-gradient(145deg,#121b21,#0e151a); box-shadow:0 14px 36px rgba(0,0,0,.18);}
.terrain-grid {display:grid; grid-template-columns:repeat(var(--cols),minmax(0,1fr)); gap:4px;}
.terrain-cell {display:grid; place-items:center; aspect-ratio:1.12; min-height:20px; border:1px solid rgba(255,255,255,.045);
  border-radius:5px; color:rgba(255,247,230,.68); font-size:clamp(.52rem, .9vw, .78rem); font-weight:720;
  text-shadow:0 1px 2px rgba(0,0,0,.55); transition:transform .12s ease, filter .12s ease;}
.terrain-cell:hover {transform:scale(1.08); filter:brightness(1.2); z-index:1;}
.sw-legend {display:flex; flex-wrap:wrap; gap:8px 16px; padding:10px 2px 0; color:var(--muted); font-size:.76rem;}
.sw-legend b {color:#f1eee7; margin-right:4px;}
.sw-foot {margin-top:1.25rem; padding-top:12px; border-top:1px solid rgba(255,255,255,.07); color:#819097; font-size:.76rem;}
@media (max-width: 760px) {
  .block-container {padding:1.1rem .8rem 2rem;}
  .sw-title {font-size:1.65rem;}
  .sw-live {font-size:.59rem; padding:5px 7px;}
  .terrain-grid {gap:2px;}
  .terrain-cell {border-radius:3px; min-height:14px;}
}
</style>
''', unsafe_allow_html=True)

if 'mission' not in st.session_state:
    st.session_state.mission = Mission(ledger_path=Path('data/events') / (uuid.uuid4().hex + '.jsonl'))
m = st.session_state.mission

st.markdown('''
<div class="sw-brand">
  <div class="sw-mark">◈</div>
  <div>
    <div class="sw-kicker">Arrakis Pulse · Simulated prototype</div>
    <div class="sw-title">SANDWALK</div>
    <div class="sw-subtitle">Every move makes a sound. Plan quietly. Spend water carefully. Check what you’re told.</div>
  </div>
  <div class="sw-live">● SIMULATION LIVE</div>
</div>
''', unsafe_allow_html=True)

controls, dashboard = st.columns([0.82, 2.18], gap='large')
with controls:
    with st.container(border=True):
        st.markdown('<div class="sw-section-kicker">Mission console</div>', unsafe_allow_html=True)
        st.subheader('Control the run')
        st.markdown('<div class="sw-panel-note">Each action changes the shared world state and is recorded in the evidence chain.</div>', unsafe_allow_html=True)
        if st.button('▶  Start / advance mission', use_container_width=True, type='primary'):
            m.tick()
        if st.button('⚠  Spoof sensor S-04', use_container_width=True):
            m.spoof()
        if st.button('⟳  Clear spoof', use_container_width=True):
            m.sensors.clear()
            m.ledger.append('spoof_cleared', {'sensor': 'S-04'})
        if st.button('＋  Inject +8 u reported yield', use_container_width=True):
            m.report_adjustment(8.0)
        st.markdown('<div class="sw-section-kicker" style="margin-top:1rem">Resource intervention</div>', unsafe_allow_html=True)
        cut = st.slider('Cut available water (L)', 0, 30, 10)
        if st.button('↓  Cut water supply', use_container_width=True):
            m.cut_water(cut)
        if st.button('↺  Reset mission', use_container_width=True):
            st.session_state.mission = m.reset()
            st.rerun()

    with st.container(border=True):
        st.markdown('<div class="sw-section-kicker">Planner view</div>', unsafe_allow_html=True)
        st.subheader('Route comparison')
        for label, item in comparison_routes(m.world):
            if item:
                selected = label == 'Balanced' and m.route.goal == item[1]
                cls = 'sw-route selected' if selected else 'sw-route'
                st.markdown(f'<div class="{cls}"><strong>{label}</strong><span>{len(item[2])-1} moves&nbsp; · &nbsp;{item[3]:.1f} L</span></div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="sw-route"><strong>{label}</strong><span>Infeasible</span></div>', unsafe_allow_html=True)
        if m.route.goal:
            st.info('Selected plan · ' + m.route.reason)
        else:
            st.error(m.route.reason)

with dashboard:
    st.markdown('<div class="sw-section-kicker">Live telemetry</div>', unsafe_allow_html=True)
    a, b, c, d = st.columns(4, gap='small')
    a.metric('Verified spice', f'{m.world.extracted:.1f} u')
    b.metric('Water remaining', f'{m.world.water:.1f} L', delta=f'{m.config.initial_water-m.world.water:.1f} L used', delta_color='inverse')
    c.metric('Worm exposure', f'{m.world.exposure:.2f}')
    d.metric('S-04 trust', f'{m.sensors.trust["S-04"]:.2f}', delta='spoofed' if m.sensors.spoofed else 'nominal', delta_color='inverse' if m.sensors.spoofed else 'normal')

    st.markdown('<div style="height:1rem"></div>', unsafe_allow_html=True)
    map_head, mission_state = st.columns([1.45, 1])
    with map_head:
        st.subheader('Terrain and selected route')
    with mission_state:
        st.markdown(f'<div class="sw-panel-note" style="text-align:right;padding-top:.55rem">STEP {m.world.step_count:03d} &nbsp;·&nbsp; HARVESTER AT {m.world.position[0]},{m.world.position[1]}</div>', unsafe_allow_html=True)

    route = set(m.route.route)
    cell_html = []
    for y in range(m.world.config.height):
        for x in range(m.world.config.width):
            p = (x, y)
            cell = m.world.cells[p]
            if cell.blocked:
                color, glyph = '#293238', '×'
            elif p == m.world.position:
                color, glyph = '#f1dcae', 'H'
            elif p in m.world.worms:
                color, glyph = '#94493e', 'W'
            elif p in route:
                color, glyph = '#b88c4f', '·'
            elif cell.risk > .48:
                color, glyph = '#813f36', '·'
            elif cell.spice > 0:
                color, glyph = '#785d3d', '✦'
            else:
                color, glyph = '#17232a', '·'
            title = f'Cell {x},{y} | spice {cell.spice:.1f} | vibration {cell.vibration:.2f} | worm exposure {cell.risk:.2f}'
            cell_html.append(f'<div class="terrain-cell" title="{title}" style="background:{color}">{glyph}</div>')
    st.markdown(f'<div class="terrain-wrap"><div class="terrain-grid" style="--cols:{m.world.config.width}">{"".join(cell_html)}</div><div class="sw-legend"><span><b style="color:#f1dcae">H</b>Harvester</span><span><b style="color:#e6bb72">·</b>Selected route</span><span><b style="color:#d5a15a">✦</b>Spice</span><span><b style="color:#dd8173">W</b>Worm</span><span><b style="color:#a95447">●</b>Elevated exposure</span><span><b style="color:#77838a">×</b>Blocked</span></div></div>', unsafe_allow_html=True)

    if m.alerts:
        st.warning(m.alerts[-1])

    sensors, _ = m.sensors.read(m.world)
    sensor_tab, yield_tab, ledger_tab = st.tabs(['📡  Sensor telemetry', '⚖  Yield reconciliation', '🔐  Evidence ledger'])
    with sensor_tab:
        st.caption('Independent observations compared against neighboring sensors and the physical prior.')
        st.dataframe([{'Sensor': r.sensor_id, 'Vibration': round(r.vibration, 3), 'Trust': round(r.confidence, 2), 'Status': 'SPOOFED' if r.spoofed else 'Nominal'} for r in sensors], use_container_width=True, hide_index=True)
    with yield_tab:
        check = m.yield_check()
        expected, reported, delta = st.columns(3)
        expected.metric('Expected physical estimate', f'{check["expected"]:.1f} u')
        reported.metric('Machine reported', f'{check["reported"]:.1f} u')
        delta.metric('Difference', f'{check["discrepancy"]:+.1f} u', delta='Review' if check['alert'] else 'Within tolerance', delta_color='inverse' if check['alert'] else 'normal')
        st.info(check['explanation'] if check['alert'] else check['explanation'])
    with ledger_tab:
        ok, message = m.verification()
        if ok:
            st.success('✓  ' + message)
        else:
            st.error('!  ' + message)
        with st.expander(f'Event history · {len(m.ledger.events)} events'):
            st.dataframe([{'#': e['sequence'], 'Event': e['type'], 'Hash': e['hash'][:14] + '…'} for e in reversed(m.ledger.events)], hide_index=True, use_container_width=True)

st.markdown('<div class="sw-foot">Deterministic rules-based prototype · Simulated indicators are not validated field measurements.</div>', unsafe_allow_html=True)
