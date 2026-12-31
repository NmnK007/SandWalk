import streamlit as st
from src.sandwalk.simulation import Mission
from src.sandwalk.planner import comparison_routes
from pathlib import Path
import uuid

st.set_page_config(page_title='SANDWALK | Arrakis Pulse',page_icon='◈',layout='wide')
st.markdown('''<style>
:root{--sand:#e8b96d;--ink:#101820;--panel:#17232c;--muted:#92a1a9}
.stApp{background:radial-gradient(ellipse at 70% 0%,#293640,#101820 65%);color:#f1eee8}
[data-testid="stMetric"]{background:#17232c;border:1px solid #35434c;padding:14px;border-radius:10px}
[data-testid="stMetricValue"]{color:#efc27b}.stButton button{border-radius:7px;font-weight:650}
.small{color:#92a1a9;font-size:.88rem}.tag{color:#efc27b;letter-spacing:.12em;font-weight:700}
</style>''',unsafe_allow_html=True)
if 'mission' not in st.session_state: st.session_state.mission=Mission(ledger_path=Path('data/events')/(uuid.uuid4().hex+'.jsonl'))
m=st.session_state.mission
st.markdown('<div class="tag">ARRAKIS PULSE · LOCAL SIMULATED PROTOTYPE</div>',unsafe_allow_html=True)
st.title('SANDWALK')
st.caption('Every move makes a sound. Plan quietly, spend water carefully, check what you’re told.')
left,main=st.columns([1,2.2],gap='large')
with left:
    st.subheader('Mission controls')
    if st.button('▶  Start / advance mission',use_container_width=True): m.tick()
    if st.button('⚠  Spoof sensor S-04',use_container_width=True): m.spoof()
    if st.button('⟳  Clear spoof',use_container_width=True): m.sensors.clear();m.ledger.append('spoof_cleared',{'sensor':'S-04'})
    if st.button('＋  Inject +8 u reported yield',use_container_width=True): m.report_adjustment(8.0)
    cut=st.slider('Cut available water (L)',0,30,10)
    if st.button('Cut water supply',use_container_width=True): m.cut_water(cut)
    if st.button('Reset mission',use_container_width=True): st.session_state.mission=m.reset(); st.rerun()
    st.markdown('---')
    st.subheader('Route comparison')
    for label,item in comparison_routes(m.world):
        if item: st.write(f'**{label}** · {len(item[2])-1} moves · {item[3]:.1f} L')
        else: st.write(f'**{label}** · infeasible')
    if m.route.goal: st.info('Selected: '+m.route.reason)
    else: st.error(m.route.reason)
with main:
    a,b,c,d=st.columns(4)
    a.metric('Verified spice',f'{m.world.extracted:.1f} u')
    b.metric('Water remaining',f'{m.world.water:.1f} L',delta=f'{m.config.initial_water-m.world.water:.1f} L used',delta_color='inverse')
    c.metric('Worm exposure',f'{m.world.exposure:.2f}')
    d.metric('S-04 trust',f'{m.sensors.trust["S-04"]:.2f}')
    st.subheader('Live terrain · shared simulation state')
    route=set(m.route.route); cells=[]
    for y in range(m.world.config.height):
        row=[]
        for x in range(m.world.config.width):
            p=(x,y); c0=m.world.cells[p]
            color='#353c40' if c0.blocked else '#bd8f52' if c0.spice else '#806441'
            if c0.risk>.48:color='#a94938'
            if p in route:color='#e5b75f'
            if p==m.world.position:color='#fff2bd'
            glyph='×' if c0.blocked else 'H' if p==m.world.position else 'W' if p in m.world.worms else '✦' if c0.spice>0 else '·'
            row.append(f'<div title="{p}: spice {c0.spice:.1f}, risk {c0.risk:.2f}" style="background:{color}">{glyph}</div>')
        cells.extend(row)
    st.markdown(f'<div style="display:grid;grid-template-columns:repeat({m.config.width},1fr);gap:3px;padding:9px;background:#11191f;border-radius:9px">{"".join(cells)}</div>',unsafe_allow_html=True)
    st.caption('H harvester · W worm · ✦ spice · gold selected route · red elevated worm exposure · × blocked')
    sensors,_=m.sensors.read(m.world)
    st.subheader('Independent sensor telemetry')
    st.dataframe([{'Sensor':r.sensor_id,'Vibration':round(r.vibration,3),'Trust':round(r.confidence,2),'Status':'SPOOFED' if r.spoofed else 'Nominal'} for r in sensors],use_container_width=True,hide_index=True)
    check=m.yield_check()
    st.subheader('Yield reconciliation')
    st.write(f'Expected physical estimate **{check["expected"]:.1f} u** · reported **{check["reported"]:.1f} u** · discrepancy **{check["discrepancy"]:+.1f} u**')
    st.caption(check['explanation'])
    st.subheader('Evidence ledger')
    ok,msg=m.verification(); st.success(msg) if ok else st.error(msg)
    with st.expander(f'Event history · {len(m.ledger.events)} events'):
        st.dataframe([{'#':e['sequence'],'Event':e['type'],'Hash':e['hash'][:14]+'…'} for e in reversed(m.ledger.events)],hide_index=True,use_container_width=True)
    if m.alerts:
        st.warning(m.alerts[-1])
st.markdown('<div class="small">Deterministic rules-based prototype. Simulated indicators are not validated field measurements.</div>',unsafe_allow_html=True)


