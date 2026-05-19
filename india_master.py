# -*- coding: utf-8 -*-
"""
India Sector Master Analysis
Run: python -X utf8 india_master.py
Output: india_sector_analysis.html  (opens automatically)
"""

import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import datetime as dt
import yfinance as yf
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import webbrowser, os

# ================================================================
# SECTION 0: CONFIG
# ================================================================
YEARS      = 10
END_DATE   = dt.datetime.now()
START_DATE = END_DATE - dt.timedelta(days=365 * YEARS)

INDEX_SECTOR_MAP = {
    '^CNXAUTO':  'Auto',    '^NSEBANK':  'Banking', '^CNXENERGY': 'Energy',
    '^CNXFMCG':  'FMCG',   '^CNXINFRA': 'Infra',   '^CNXIT':     'IT',
    '^CNXMETAL': 'Metal',  '^CNXPHARMA':'Pharma',  '^CNXREALTY': 'Realty',
}
SECTORS = list(INDEX_SECTOR_MAP.values())


SECTOR_STOCKS = {
    'Auto': [
        'MARUTI.NS',       # Largest passenger car maker, domestic demand proxy
        'TMCV.NS',   # EV leader + JLR global exposure
        'BAJAJ-AUTO.NS',   # 2-wheeler exports + premium segment
        'M&M.NS',          # SUV dominance + EV tractor play
        'EICHERMOT.NS',    # Royal Enfield, premium 2W, high margins
    ],
    'Banking': [
        'HDFCBANK.NS',     # Largest private bank by assets
        'ICICIBANK.NS',    # Fastest growing large private bank
        'SBIN.NS',         # Largest PSU bank, rate-sensitive
        'KOTAKBANK.NS',    # Conservative, quality compounder
        'AXISBANK.NS',     # Mid-large private, high beta to credit cycle
    ],
    'Energy': [
        'RELIANCE.NS',     # Diversified — O2C, retail, Jio
        'NTPC.NS',         # Thermal + renewable power, PSU
        'POWERGRID.NS',    # Transmission monopoly, defensive
        'ONGC.NS',         # Upstream crude, commodity-linked
        'COALINDIA.NS',    # Coal monopoly, high dividend yield
    ],
    'FMCG': [
        'HINDUNILVR.NS',   # Largest FMCG, 50+ brands
        'ITC.NS',          # Cigarettes + FMCG + Hotels diversified
        'NESTLEIND.NS',    # Premium foods, consistent compounder
        'BRITANNIA.NS',    # Biscuits + dairy, strong rural reach
        'DABUR.NS',        # Ayurvedic/health FMCG, rural + exports
    ],
    'Infra': [
        'LT.NS',           # Engineering conglomerate, order-book driven
        'ADANIPORTS.NS',   # Largest port operator, logistics play
        'ULTRACEMCO.NS',   # Largest cement co, capex cycle proxy
        'BHARTIARTL.NS',   # Telecom infra + Africa + B2B
        'IRFC.NS',         # Railway financing, PSU bond proxy
    ],
    'IT': [
        'TCS.NS',          # Largest IT, BFSI-heavy, stable
        'INFY.NS',         # #2 IT, high deal wins, margin focus
        'HCLTECH.NS',      # Products + services, strong engineering
        'WIPRO.NS',        # Turnaround story, global delivery
        'TECHM.NS',        # Telecom IT + AI, high-beta IT play
    ],
    'Metal': [
        'TATASTEEL.NS',    # Integrated steel, India + Europe
        'JSWSTEEL.NS',     # Largest domestic steel capacity
        'HINDALCO.NS',     # Aluminium + Novelis global operations
        'COALINDIA.NS',    # Mining proxy, commodity cycle
        'NMDC.NS',         # Iron ore PSU, upstream metals
    ],
    'Pharma': [
        'SUNPHARMA.NS',    # Largest pharma, specialty + generics
        'DRREDDY.NS',      # US generics + branded India
        'CIPLA.NS',        # Respiratory + domestic defensive
        'DIVISLAB.NS',     # API exports, high-margin niche
        'TORNTPHARM.NS',   # Branded generics, recession-resilient
    ],
    'Realty': [
        'DLF.NS',          # Largest developer, luxury + commercial
        'GODREJPROP.NS',   # Pan-India residential, brand premium
        'LODHA.NS',    # Lodha — Mumbai residential volume play
        'OBEROIRLTY.NS',   # Luxury niche, high margins
        'PRESTIGE.NS',     # South India leader, expanding nationally
    ],
}

# Economic regime mapping 2000Q1-2026Q4 (104 quarters)
_periods  = pd.period_range('2000Q1', '2026Q4', freq='Q').astype(str).tolist()
_regimes  = [
    'Expansion','Expansion','Expansion','Expansion',
    'Recession','Recession','Recession','Recession',
    'Recession','Reflation','Reflation','Expansion',
    'Expansion','Expansion','Expansion','Expansion',
    'Expansion','Expansion','Expansion','Expansion',
    'Expansion','Expansion','Expansion','Expansion',
    'Expansion','Expansion','Expansion','Expansion',
    'Expansion','Expansion','Reflation','Stagflation',
    'Stagflation','Stagflation','Recession','Recession',
    'Recession','Recession','Reflation','Reflation',
    'Reflation','Reflation','Expansion','Stagflation',
    'Stagflation','Stagflation','Stagflation','Stagflation',
    'Stagflation','Stagflation','Stagflation','Stagflation',
    'Stagflation','Stagflation','Recession','Recession',
    'Expansion','Expansion','Expansion','Expansion',
    'Expansion','Expansion','Expansion','Expansion',
    'Expansion','Expansion','Expansion','Recession',
    'Recession','Recession','Expansion','Expansion',
    'Expansion','Expansion','Expansion','Expansion',
    'Expansion','Expansion','Expansion','Expansion',
    'Recession','Recession','Recession','Reflation',
    'Reflation','Reflation','Reflation','Reflation',
    'Reflation','Stagflation','Stagflation','Stagflation',
    'Expansion','Expansion','Expansion','Expansion',
    'Expansion','Expansion','Expansion','Expansion',
    'Expansion','Expansion','Expansion','Expansion',
    'Expansion','Expansion','Expansion','Expansion',
]
REGIME_DF = pd.DataFrame({'Regime': _regimes}, index=pd.PeriodIndex(_periods, freq='Q'))

RBI_CYCLES = {
    '2016Q1':'cutting','2016Q2':'neutral','2016Q3':'neutral','2016Q4':'cutting',
    '2017Q1':'neutral','2017Q2':'neutral','2017Q3':'cutting','2017Q4':'neutral',
    '2018Q1':'neutral','2018Q2':'hiking', '2018Q3':'hiking', '2018Q4':'neutral',
    '2019Q1':'cutting','2019Q2':'cutting','2019Q3':'cutting','2019Q4':'cutting',
    '2020Q1':'cutting','2020Q2':'cutting','2020Q3':'neutral','2020Q4':'neutral',
    '2021Q1':'neutral','2021Q2':'neutral','2021Q3':'neutral','2021Q4':'neutral',
    '2022Q1':'neutral','2022Q2':'hiking', '2022Q3':'hiking', '2022Q4':'hiking',
    '2023Q1':'hiking', '2023Q2':'neutral','2023Q3':'neutral','2023Q4':'neutral',
    '2024Q1':'neutral','2024Q2':'neutral','2024Q3':'neutral','2024Q4':'neutral',
    '2025Q1':'cutting','2025Q2':'cutting','2025Q3':'neutral','2025Q4':'neutral',
    '2026Q1':'neutral','2026Q2':'neutral','2026Q3':'neutral','2026Q4':'neutral',
}
RBI_DF = pd.DataFrame({'rbi_cycle': RBI_CYCLES}).rename_axis('period')
RBI_DF.index = pd.PeriodIndex(RBI_DF.index, freq='Q')

REGIME_COLORS = {
    'Expansion':'#2ecc71','Recession':'#e74c3c',
    'Reflation':'#f39c12','Stagflation':'#e67e22',
}

# ================================================================
# SECTION 1: DATA DOWNLOAD
# ================================================================
print("Downloading sector index data...")
idx_raw = yf.download(list(INDEX_SECTOR_MAP.keys()), start=START_DATE, end=END_DATE,
                      auto_adjust=True, progress=False)['Close']
idx_raw.dropna(axis=1, thresh=int(len(idx_raw)*0.8), inplace=True)
idx_raw.rename(columns=INDEX_SECTOR_MAP, inplace=True)
# keep only sectors whose index was available
SECTORS = [s for s in SECTORS if s in idx_raw.columns]
print(f"  Sector indices: {len(SECTORS)} available")

print("Downloading stock data...")
ALL_TICKERS = [t for tl in SECTOR_STOCKS.values() for t in tl]
stk_raw  = yf.download(ALL_TICKERS, start=END_DATE-dt.timedelta(days=420),
                       end=END_DATE, auto_adjust=True, progress=False)
stk_close  = stk_raw['Close']
stk_volume = stk_raw['Volume']
print(f"  Stocks downloaded: {stk_close.shape[1]} tickers with data")

# ================================================================
# SECTION 2: SECTOR REGIME ANALYSIS
# ================================================================
q_prices  = idx_raw[SECTORS].resample('QE').last()
q_returns = q_prices.pct_change().dropna()
q_returns.index = q_returns.index.to_period('Q')

df = q_returns.copy()
df['Regime']    = REGIME_DF['Regime'].reindex(df.index)
df['rbi_cycle'] = RBI_DF['rbi_cycle'].reindex(df.index)
df.dropna(subset=['Regime'], inplace=True)

# Relative strength vs equal-weighted basket
df['basket'] = df[SECTORS].mean(axis=1)
for s in SECTORS:
    df[f'rs_{s}'] = df[s] - df['basket']

# Current context
cur_q      = pd.Period(END_DATE, freq='Q')
cur_regime = REGIME_DF.loc[cur_q, 'Regime'] if cur_q in REGIME_DF.index else 'Expansion'
cur_rbi    = RBI_DF.loc[cur_q, 'rbi_cycle']  if cur_q in RBI_DF.index  else 'neutral'
print(f"Current regime: {cur_regime}  |  RBI cycle: {cur_rbi}")

# Regime stats
stats_rows = []
for regime in df['Regime'].dropna().unique():
    sub = df[df['Regime']==regime][SECTORS]
    for sec in SECTORS:
        s = sub[sec].dropna()
        if not len(s): continue
        stats_rows.append({
            'Regime': regime, 'Sector': sec,
            'Avg%':   round(s.mean()*100, 2),
            'Median%':round(s.median()*100,2),
            'Std%':   round(s.std()*100, 2),
            'WinRate':round((s>0).mean()*100, 1),
            'Sharpe': round(s.mean()/s.std(), 3) if s.std()>0 else 0,
            'N':      len(s),
        })
stats_df = pd.DataFrame(stats_rows)

# RBI cycle stats
rbi_rows = []
for cyc in ['hiking','cutting','neutral']:
    sub = df[df['rbi_cycle']==cyc][SECTORS]
    for sec in SECTORS:
        s = sub[sec].dropna()
        if not len(s): continue
        rbi_rows.append({
            'RBI':  cyc.capitalize(), 'Sector': sec,
            'Avg%': round(s.mean()*100,2),
            'WinRate': round((s>0).mean()*100,1), 'N': len(s),
        })
rbi_df = pd.DataFrame(rbi_rows)

# Z-score matrices
def zscore_mat(pivot):
    return (pivot - pivot.mean()) / pivot.std()

avg_pivot    = stats_df.pivot(index='Regime', columns='Sector', values='Avg%')
wr_pivot     = stats_df.pivot(index='Regime', columns='Sector', values='WinRate')
sharpe_pivot = stats_df.pivot(index='Regime', columns='Sector', values='Sharpe')
z_avg        = zscore_mat(avg_pivot)
z_sharpe     = zscore_mat(sharpe_pivot)

# Cycle preference
cp_best  = avg_pivot.idxmax(axis=0).rename('Best Regime')
cp_worst = avg_pivot.idxmin(axis=0).rename('Worst Regime')
cycle_pref = pd.concat([cp_best, cp_worst], axis=1)

# ================================================================
# SECTION 3: STOCK TECHNICAL SIGNALS
# ================================================================

def _rsi(s, p=14):
    d = s.diff()
    g = d.clip(lower=0).ewm(com=p-1, min_periods=p).mean()
    l = (-d.clip(upper=0)).ewm(com=p-1, min_periods=p).mean()
    return 100 - 100/(1 + g/l.replace(0,np.nan))

def _macd(s, f=12, sl=26, sg=9):
    m  = s.ewm(span=f,adjust=False).mean() - s.ewm(span=sl,adjust=False).mean()
    return m, m.ewm(span=sg,adjust=False).mean()

def bias(score):
    return 'Bullish' if score>0 else ('Bearish' if score<0 else 'Neutral')

stock_results = {}
for ticker in ALL_TICKERS:
    # handle both flat and MultiIndex columns from batch download
    if ticker not in stk_close.columns:
        continue
    c = stk_close[ticker].dropna()
    v = stk_volume[ticker].dropna() if ticker in stk_volume.columns else pd.Series(dtype=float)
    if len(c) < 60:
        continue

    e20  = c.ewm(span=20,  adjust=False).mean()
    e50  = c.ewm(span=50,  adjust=False).mean()
    e200 = c.ewm(span=200, adjust=False).mean()
    rsi_s   = _rsi(c)
    ml, ms  = _macd(c)
    v20     = v.rolling(20).mean() if len(v) else pd.Series(dtype=float)

    px_   = float(c.iloc[-1])
    rsi_  = float(rsi_s.iloc[-1])
    m_    = float(ml.iloc[-1])
    msv   = float(ms.iloc[-1])
    e20v  = float(e20.iloc[-1])
    e50v  = float(e50.iloc[-1])
    e200v = float(e200.iloc[-1])
    vr    = float(v.iloc[-1]/v20.iloc[-1]) if len(v20) and float(v20.iloc[-1])>0 else 1.0
    h52   = float(c.tail(252).max())
    l52   = float(c.tail(252).min())
    pct_h = (px_-h52)/h52*100
    rpos  = (px_-l52)/(h52-l52)*100 if (h52-l52)>0 else 50

    mom3  = float(c.pct_change(63).iloc[-1]*100)  if len(c)>63  else 0.0
    mom6  = float(c.pct_change(126).iloc[-1]*100) if len(c)>126 else 0.0
    mom12 = float(c.pct_change(252).iloc[-1]*100) if len(c)>252 else 0.0

    sw=0
    if rsi_<40:   sw+=1
    elif rsi_>65: sw-=1
    sw += 1 if m_>msv    else -1
    sw += 1 if px_>e20v  else -1

    ps=0
    ps += 1 if e50v>e200v else -1
    ps += 1 if px_>e200v  else -1
    ps += 1 if rsi_>50    else -1
    if pct_h>-15:  ps+=1
    elif pct_h<-30:ps-=1
    if mom6>10:    ps+=1
    elif mom6<-10: ps-=1

    stock_results[ticker] = dict(
        ticker=ticker.replace('.NS',''),
        price=px_, rsi=rsi_, e20=e20v, e50=e50v, e200=e200v,
        h52=h52, l52=l52, pct_h=pct_h, rpos=rpos,
        mom3=mom3, mom6=mom6, mom12=mom12, vr=vr,
        sw_score=sw, sw_bias=bias(sw),
        ps_score=ps, ps_bias=bias(ps),
    )

print(f"  Stock signals computed: {len(stock_results)}/{len(ALL_TICKERS)}")

# ================================================================
# SECTION 4: SECTOR-BY-SECTOR CONSOLE REPORT
# ================================================================
SEP = '='*105
print(f"\n{SEP}")
print(f"  INDIA SECTOR MASTER ANALYSIS  |  Regime: {cur_regime}  |  RBI: {cur_rbi.capitalize()}  |  {END_DATE:%d-%b-%Y}")
print(SEP)

for sec in SECTORS:
    # Regime stats for this sector in current regime
    mask = (stats_df['Sector']==sec) & (stats_df['Regime']==cur_regime)
    row  = stats_df[mask].iloc[0] if mask.any() else None
    z_   = float(z_avg.loc[cur_regime, sec]) if (cur_regime in z_avg.index and sec in z_avg.columns) else 0
    zs_  = float(z_sharpe.loc[cur_regime, sec]) if (cur_regime in z_sharpe.index and sec in z_sharpe.columns) else 0

    # RBI stats
    rbi_mask = (rbi_df['Sector']==sec) & (rbi_df['RBI']==cur_rbi.capitalize())
    rbi_row  = rbi_df[rbi_mask].iloc[0] if rbi_mask.any() else None

    # Cycle stats all regimes
    all_r = stats_df[stats_df['Sector']==sec].set_index('Regime')['Avg%'].to_dict()

    best  = cycle_pref.loc[sec,'Best Regime']  if sec in cycle_pref.index else 'N/A'
    worst = cycle_pref.loc[sec,'Worst Regime'] if sec in cycle_pref.index else 'N/A'
    best_val  = avg_pivot.loc[best, sec]   if best in avg_pivot.index  else 0
    worst_val = avg_pivot.loc[worst, sec]  if worst in avg_pivot.index else 0

    idx_sym = [k for k,v in INDEX_SECTOR_MAP.items() if v==sec]
    sym_str = idx_sym[0] if idx_sym else ''
    print(f"\n{'':=<105}")
    print(f"  SECTOR: {sec}  ({sym_str})")
    if row is not None:
        print(f"  Regime ({cur_regime}): Z={z_:+.2f}  SharpZ={zs_:+.2f}  WinRate={row['WinRate']:.0f}%  AvgQtr={row['Avg%']:+.2f}%  N={row['N']}q")
    if rbi_row is not None:
        print(f"  RBI    ({cur_rbi}):   AvgQtr={rbi_row['Avg%']:+.2f}%  WinRate={rbi_row['WinRate']:.0f}%  N={rbi_row['N']}q")
    all_str = '  '.join([f"{r}: {v:+.1f}%" for r,v in sorted(all_r.items())])
    print(f"  All Regimes: {all_str}")
    print(f"  Best: {best} ({best_val:+.1f}%)   Worst: {worst} ({worst_val:+.1f}%)")
    print(f"  {'Stock':<14} {'CMP':>9} {'RSI':>5}  {'3M%':>6} {'6M%':>6} {'12M%':>6}  {'52W%':>6}  {'Swing':<10}  {'Position'}")
    print(f"  {'-'*95}")
    for t in SECTOR_STOCKS.get(sec,[]):
        r = stock_results.get(t)
        if not r:
            print(f"  {t:<20}  -- no data --")
            continue
        sw_tag = '(+)' if r['sw_bias']=='Bullish' else ('(-)' if r['sw_bias']=='Bearish' else '( )')
        ps_tag = '(+)' if r['ps_bias']=='Bullish' else ('(-)' if r['ps_bias']=='Bearish' else '( )')
        print(f"  {r['ticker']:<14} {r['price']:>9.1f} {r['rsi']:>5.1f}"
              f"  {r['mom3']:>+6.1f} {r['mom6']:>+6.1f} {r['mom12']:>+6.1f}"
              f"  {r['pct_h']:>+5.1f}%"
              f"  {sw_tag}{r['sw_bias']:<8}  {ps_tag}{r['ps_bias']}")

print(f"\n{SEP}\n")

# ================================================================
# SECTION 5: BUILD CHARTS
# ================================================================

# --- Chart 1: Z-Score Heatmap with Win Rate annotations ---
ann_text = []
for regime in z_avg.index:
    row_ann = []
    for sec in z_avg.columns:
        a  = avg_pivot.loc[regime,sec] if sec in avg_pivot.columns else 0
        wr = wr_pivot.loc[regime,sec]  if sec in wr_pivot.columns  else 0
        row_ann.append(f"{a:+.1f}%<br>WR:{wr:.0f}%")
    ann_text.append(row_ann)

fig1 = go.Figure(go.Heatmap(
    z=z_avg.values, x=z_avg.columns.tolist(), y=z_avg.index.tolist(),
    text=ann_text, texttemplate='%{text}', textfont=dict(size=10),
    colorscale='RdYlGn', zmid=0, colorbar=dict(title='Z-Score'),
    hovertemplate='<b>%{y} — %{x}</b><br>Z: %{z:.2f}<extra></extra>'
))
fig1.update_layout(
    title='India Sector: Return Z-Score by Economic Regime  (cell = avg return + win rate)',
    xaxis_title='Sector', yaxis_title='Regime', height=420, width=1100,
    title_x=0.5, font=dict(size=11), margin=dict(t=60,b=40,l=100,r=40)
)

# --- Chart 2: Sharpe Z-Score Heatmap ---
fig2 = go.Figure(go.Heatmap(
    z=z_sharpe.values, x=z_sharpe.columns.tolist(), y=z_sharpe.index.tolist(),
    text=[[f"{v:+.2f}" for v in row] for row in z_sharpe.values],
    texttemplate='%{text}', textfont=dict(size=11),
    colorscale='RdYlGn', zmid=0, colorbar=dict(title='Sharpe Z'),
    hovertemplate='<b>%{y} — %{x}</b><br>Sharpe Z: %{z:.2f}<extra></extra>'
))
fig2.update_layout(
    title='India Sector: Risk-Adjusted Z-Score (Return / Volatility) by Regime',
    xaxis_title='Sector', yaxis_title='Regime',
    height=380, width=1100, title_x=0.5, font=dict(size=11),
    margin=dict(t=60,b=40,l=100,r=40)
)

# --- Chart 3: Sector Regime Performance Grid (3x3) ---
fig3 = make_subplots(rows=3, cols=3, subplot_titles=SECTORS,
                     horizontal_spacing=0.07, vertical_spacing=0.12)
regime_order = ['Recession','Stagflation','Expansion','Reflation']
for idx, sec in enumerate(SECTORS):
    r, c = divmod(idx, 3)
    sub  = stats_df[stats_df['Sector']==sec].copy()
    sub  = sub[sub['Regime'].isin(regime_order)]
    sub  = sub.sort_values('Avg%')
    colors = []
    for reg in sub['Regime']:
        if reg == cur_regime:      colors.append('#f39c12')  # orange = current
        elif sub.loc[sub['Regime']==reg,'Avg%'].values[0] >= 0: colors.append('#2980b9')
        else:                      colors.append('#c0392b')
    fig3.add_trace(go.Bar(
        x=sub['Avg%'], y=sub['Regime'], orientation='h',
        marker_color=colors,
        text=[f"{a:+.1f}%(WR:{w:.0f}%)" for a,w in zip(sub['Avg%'],sub['WinRate'])],
        textposition='auto',
        hovertemplate='<b>%{y}</b><br>Avg: %{x:.2f}%<extra></extra>',
        showlegend=False,
    ), row=r+1, col=c+1)
    fig3.add_vline(x=0, line_dash='dash', line_color='gray', line_width=1, row=r+1, col=c+1)

fig3.update_layout(
    title='Sector Performance by Regime  (orange bar = current regime)',
    height=800, width=1100, template='plotly_white', title_x=0.5,
    margin=dict(t=80,b=40,l=80,r=40)
)

# --- Chart 4: RBI Cycle Analysis (3-panel) ---
fig4 = make_subplots(rows=1, cols=3, subplot_titles=['Hiking','Cutting','Neutral'],
                     shared_yaxes=True, horizontal_spacing=0.05)
cyc_col = {'Hiking':'#d62728','Cutting':'#2ca02c','Neutral':'#1f77b4'}
for ci, cyc in enumerate(['Hiking','Cutting','Neutral']):
    sub = rbi_df[rbi_df['RBI']==cyc].sort_values('Avg%')
    if sub.empty: continue
    colors = ['#2ecc71' if v>=0 else '#e74c3c' for v in sub['Avg%']]
    fig4.add_trace(go.Bar(
        x=sub['Avg%'], y=sub['Sector'], orientation='h', marker_color=colors,
        text=[f"{a:+.1f}% WR:{w:.0f}%" for a,w in zip(sub['Avg%'],sub['WinRate'])],
        textposition='auto', showlegend=False,
        hovertemplate='<b>%{y}</b><br>%{x:.2f}%<extra></extra>'
    ), row=1, col=ci+1)
    fig4.add_vline(x=0, line_dash='dash', line_color='gray', line_width=1, row=1, col=ci+1)

fig4.update_layout(
    title=f'Sector Performance by RBI Rate Cycle  (current: {cur_rbi.capitalize()})',
    height=480, width=1100, template='plotly_white', title_x=0.5,
    margin=dict(t=80,b=40,l=80,r=40)
)

# --- Chart 5: Stock Signals Table ---
tbl_rows = []
for sec in SECTORS:
    for t in SECTOR_STOCKS.get(sec,[]):
        r = stock_results.get(t)
        if not r: continue
        tbl_rows.append({
            'Sector': sec, 'Stock': r['ticker'],
            'CMP': f"{r['price']:.1f}", 'RSI': f"{r['rsi']:.1f}",
            '3M%': f"{r['mom3']:+.1f}",  '6M%': f"{r['mom6']:+.1f}",
            '12M%':f"{r['mom12']:+.1f}", '52W Pos':f"{r['rpos']:.0f}%",
            'Swing': r['sw_bias'], 'Position': r['ps_bias'],
            '_sw': r['sw_score'], '_ps': r['ps_score'],
            '_m6': r['mom6'], '_rpos': r['rpos'],
        })
tbl_df = pd.DataFrame(tbl_rows)

def _sig_color(bias):
    return {'Bullish':'#d4edda','Bearish':'#f8d7da','Neutral':'#fff3cd'}.get(bias,'white')

def _mom_color(v):
    try: v=float(v)
    except: return 'white'
    if v>10:  return '#c3e6cb'
    if v>0:   return '#e8f5e9'
    if v>-10: return '#fde8e8'
    return '#f5c6cb'

def _rpos_color(v):
    try: v=float(str(v).replace('%',''))
    except: return 'white'
    r=int(max(0,min(255,255-v*2.55)))
    g=int(max(0,min(255,v*2.55)))
    return f'rgb({r},{g},80)'

cols_display = ['Sector','Stock','CMP','RSI','3M%','6M%','12M%','52W Pos','Swing','Position']
cell_colors  = []
for col in cols_display:
    if col in ('3M%','6M%','12M%'):
        cell_colors.append([_mom_color(v) for v in tbl_df[col]])
    elif col=='52W Pos':
        cell_colors.append([_rpos_color(v) for v in tbl_df[col]])
    elif col=='Swing':
        cell_colors.append([_sig_color(v) for v in tbl_df['Swing']])
    elif col=='Position':
        cell_colors.append([_sig_color(v) for v in tbl_df['Position']])
    elif col=='Sector':
        palette={'Auto':'#e8f4fd','Banking':'#eaf7ea','Energy':'#fef9e7',
                 'FMCG':'#fdf2f8','Infra':'#fef5e7','IT':'#e8f8f5',
                 'Metal':'#f0f3f4','Pharma':'#f9f0ff','Realty':'#fff3e0'}
        cell_colors.append([palette.get(v,'white') for v in tbl_df['Sector']])
    else:
        cell_colors.append(['white']*len(tbl_df))

fig5 = go.Figure(go.Table(
    header=dict(values=cols_display, fill_color='#1a1a2e', font=dict(color='white',size=12),
                align='center', height=32),
    cells=dict(values=[tbl_df[c] for c in cols_display],
               fill_color=cell_colors, align=['left','left']+['right']*6+['center','center'],
               font=dict(size=11), height=28)
))
fig5.update_layout(
    title='Stock Signals — Swing & Position Trade (all 27 stocks)',
    height=max(500, len(tbl_df)*30+80), width=1100, title_x=0.5,
    margin=dict(t=60,b=20,l=20,r=20)
)

# --- Chart 6: Scatter + 6M Momentum Bar ---
fig6 = make_subplots(rows=1, cols=2,
                     subplot_titles=['Swing vs Position Score (color=6M%, size=52W position)',
                                     '6M Momentum by Stock'],
                     horizontal_spacing=0.08)

for sec in SECTORS:
    xs,ys,texts,sizes,colors,hover = [],[],[],[],[],[]
    for t in SECTOR_STOCKS.get(sec,[]):
        r = stock_results.get(t)
        if not r: continue
        xs.append(r['sw_score']); ys.append(r['ps_score'])
        texts.append(r['ticker']); sizes.append(max(8,r['rpos']/8+6))
        colors.append(r['mom6']); hover.append(f"{r['ticker']}<br>CMP:{r['price']:.0f}<br>RSI:{r['rsi']:.0f}<br>3M:{r['mom3']:+.1f}% 6M:{r['mom6']:+.1f}%")
    fig6.add_trace(go.Scatter(
        x=xs, y=ys, mode='markers+text', text=texts, textposition='top center',
        name=sec, marker=dict(size=sizes, color=colors, colorscale='RdYlGn', cmin=-30, cmax=30,
                              line=dict(width=1,color='DarkSlateGrey')),
        hovertext=hover, hoverinfo='text'
    ), row=1, col=1)

# 6M momentum bar
mom_df_sorted = tbl_df.sort_values(['Sector','_m6'], ascending=[True,False])
bar_colors = ['#2ecc71' if float(v)>=0 else '#e74c3c' for v in mom_df_sorted['6M%']]
fig6.add_trace(go.Bar(
    x=mom_df_sorted['Stock'], y=mom_df_sorted['6M%'].astype(float),
    marker_color=bar_colors, showlegend=False,
    hovertemplate='<b>%{x}</b><br>6M: %{y:.1f}%<extra></extra>'
), row=1, col=2)

fig6.add_hline(y=0, line_dash='dash', line_color='gray', line_width=1, row=1, col=1)
fig6.add_vline(x=0, line_dash='dash', line_color='gray', line_width=1, row=1, col=1)
fig6.add_hline(y=0, line_dash='dash', line_color='gray', line_width=1, row=1, col=2)

for qx, qy, qtxt in [(3,4,'Both Bull'),(-3,4,'Pos Bull'),(3,-4,'Sw Bull'),(-3,-4,'Both Bear')]:
    fig6.add_annotation(x=qx, y=qy, text=qtxt, showarrow=False,
                        font=dict(size=9,color='gray'), row=1, col=1)
fig6.update_layout(
    title='Stock Signal Scatter + 6M Momentum',
    height=560, width=1200, template='plotly_white', title_x=0.5,
    margin=dict(t=80,b=60,l=60,r=40)
)
fig6.update_xaxes(tickangle=-45, row=1, col=2)

# ================================================================
# SECTION 6: ASSEMBLE HTML + OPEN
# ================================================================
date_str  = END_DATE.strftime('%d-%b-%Y')
n_stocks  = len(stock_results)
n_sectors = len(SECTORS)

STYLE = """
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:Arial,sans-serif;background:#f0f2f5}
  .pg-header{background:linear-gradient(135deg,#1a1a2e,#16213e);color:white;padding:22px 32px}
  .pg-header h1{font-size:22px;font-weight:700;margin-bottom:8px}
  .badges{display:flex;gap:12px;flex-wrap:wrap}
  .badge{background:rgba(255,255,255,0.12);border-radius:20px;padding:4px 14px;font-size:12px}
  .badge.green{background:#1e7e34}
  .badge.orange{background:#d68910}
  .section{background:white;margin:14px 20px;border-radius:10px;
           box-shadow:0 2px 6px rgba(0,0,0,0.08);overflow:hidden}
  .sec-title{background:#1a1a2e;color:white;padding:10px 18px;font-size:14px;font-weight:600}
  .chart-wrap{padding:4px}
"""

header_html = f"""<div class="pg-header">
  <h1>India Sector Master Analysis</h1>
  <div class="badges">
    <span class="badge">{date_str}</span>
    <span class="badge green">Regime: {cur_regime}</span>
    <span class="badge orange">RBI: {cur_rbi.capitalize()}</span>
    <span class="badge">{n_sectors} Sectors</span>
    <span class="badge">{n_stocks} Stocks</span>
  </div>
</div>"""

def wrap(fig, title, first=False):
    # first chart carries the Plotly CDN; rest reuse it
    pjs = 'cdn' if first else False
    chart = fig.to_html(full_html=False, include_plotlyjs=pjs, config={'responsive': True})
    return (f'<div class="section">'
            f'<div class="sec-title">{title}</div>'
            f'<div class="chart-wrap">{chart}</div>'
            f'</div>\n')

sections  = wrap(fig1, "1 &nbsp;|&nbsp; Sector Z-Score by Economic Regime (avg return + win rate)", first=True)
sections += wrap(fig2, "2 &nbsp;|&nbsp; Risk-Adjusted Z-Score (Sharpe) by Regime")
sections += wrap(fig3, "3 &nbsp;|&nbsp; Per-Sector Regime Performance Grid (orange = current regime)")
sections += wrap(fig4, f"4 &nbsp;|&nbsp; RBI Rate Cycle Analysis (current: {cur_rbi.capitalize()})")
sections += wrap(fig5, "5 &nbsp;|&nbsp; Stock Signals Table — Swing &amp; Position Trade")
sections += wrap(fig6, "6 &nbsp;|&nbsp; Swing vs Position Scatter + 6M Momentum")

full_html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>India Sector Analysis — {date_str}</title>
<style>{STYLE}</style>
</head>
<body>
{header_html}
{sections}
</body>
</html>"""

out_path = os.path.join(os.getcwd(), 'india_sector_analysis.html')
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(full_html)

# Save CSVs
stats_df.to_csv('india_sector_analysis_stats.csv', index=False)
tbl_df[cols_display].to_csv('india_sector_analysis_stocks.csv', index=False)

print(f"HTML report saved: {out_path}")
print("Saved: india_sector_analysis_stats.csv  |  india_sector_analysis_stocks.csv")
webbrowser.open(f'file:///{out_path}')
