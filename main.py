import os
import pandas as pd
import pandas_datareader.data as web
import yfinance as yf
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Carica la chiave API dal file .env
load_dotenv()
FRED_API_KEY = os.getenv("FRED_API_KEY")

def get_grade(score, is_trend=False):
    """
    Mappa il punteggio sui voti.
    Per Conditions: 5=A, 4=B, 3=C, 2=D, <=1=F
    Per Trend: 2=A, 1=B, 0=C, -1=D, -2=F
    """
    if is_trend:
        mapping = {2: "A", 1: "B", 0: "C", -1: "D", -2: "F"}
        return mapping.get(score, "F")
    else:
        mapping = {5: "A", 4: "B", 3: "C", 2: "D", 1: "F", 0: "F"}
        return mapping.get(score, "F")

def fetch_data():
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365*2.5)

    print("Scaricando dati FRED e Yahoo Finance...")
    fred_tickers = ['WALCL', 'RRPONTSYD', 'WTREGEN', 'BAMLH0A0HYM2']
    df_fred = web.DataReader(fred_tickers, 'fred', start_date, end_date, api_key=FRED_API_KEY)
    df_fred = df_fred.ffill()

    vols = yf.download(['^VIX', '^MOVE'], start=start_date, end=end_date, progress=False)['Close']
    
    df = pd.concat([df_fred, vols], axis=1).ffill().dropna()
    return df

def generate_report(df):
    # Calcolo Net Liquidity (in Billions)
    df['Net_Liquidity'] = (df['WALCL'] - df['RRPONTSYD'] - df['WTREGEN']) / 1000
    
    latest = df.iloc[-1]
    hist_2y = df.tail(504) 
    
    # Metriche core
    z_score = (latest['Net_Liquidity'] - hist_2y['Net_Liquidity'].mean()) / hist_2y['Net_Liquidity'].std()
    pctl_hy = (hist_2y['BAMLH0A0HYM2'] < latest['BAMLH0A0HYM2']).mean() * 100
    pctl_move = (hist_2y['^MOVE'] < latest['^MOVE']).mean() * 100
    pctl_vix = (hist_2y['^VIX'] < latest['^VIX']).mean() * 100
    
    change_60d = df['Net_Liquidity'].iloc[-1] - df['Net_Liquidity'].iloc[-60]
    ma60 = df['Net_Liquidity'].rolling(60).mean().iloc[-1]

    # --- NUOVA LOGICA SCORING ---
    
    # 1. Checklist Conditions
    check_liq = 1 if z_score >= 0 else 0
    check_hy = 1 if pctl_hy < 40 else 0
    check_move = 1 if pctl_move < 30 else 0
    check_vix = 1 if pctl_vix < 30 else 0
    check_trend_not_neg = 1 if change_60d > -100 else 0

    # Score Conditions: (Liquidity pesa doppio come nell'originale)
    cond_score = (check_liq * 2) + check_hy + check_move + check_vix
    
    # 2. Score Trend (Sistemato per il tuo caso +16.5)
    if change_60d > 50:
        trend_score = 2    # Voto A
    elif change_60d > 0:
        trend_score = 1    # Voto B (Il tuo caso +16.5 bn ora darà B)
    elif change_60d > -50:
        trend_score = 0    # Voto C
    elif change_60d > -150:
        trend_score = -1   # Voto D
    else:
        trend_score = -2   # Voto F

    # Output
    print("="*60)
    print(f"USD LIQUIDITY SCORECARD - {datetime.now().strftime('%Y-%m-%d')}")
    print("="*60)

    print(f"\n[0] SUMMARY GRADES")
    print(f"    Conditions: {get_grade(cond_score)}  (score {cond_score:+d})")
    print(f"    Trend     : {get_grade(trend_score, True)}  (score {trend_score:+d})")

    print(f"\n[1] NET LIQUIDITY (Fed BS - RRP - TGA)")
    print(f"    Fed assets (WALCL):   {latest['WALCL']/1000:,.1f} bn")
    print(f"    RRP total:            {latest['RRPONTSYD']/1000:,.1f} bn")
    print(f"    TGA (WTREGEN):        {latest['WTREGEN']/1000:,.1f} bn")
    print(f"    Net Liquidity:        {latest['Net_Liquidity']:,.1f} bn (z = {z_score:.2f})")
    status_liq = "BELOW" if z_score < 0 else "ABOVE"
    print(f"    -> Net liquidity materially {status_liq} its 2y average.")

    print(f"\n[2] MARKET STRESS (Credit & Volatility)")
    print(f"    HY OAS: {latest['BAMLH0A0HYM2']:.2f}% (percentile ≈ {pctl_hy:.1f}%)")
    print(f"    MOVE:   {latest['^MOVE']:.1f} (percentile ≈ {pctl_move:.1f}%)")
    print(f"    VIX:    {latest['^VIX']:.1f} (percentile ≈ {pctl_vix:.1f}%)")

    print(f"\n[3] TREND in NET LIQUIDITY")
    print(f"    60d MA Net Liquidity:  {ma60:,.1f} bn")
    print(f"    Change over last 60d:  {change_60d:,.1f} bn")
    trend_msg = "falling (material tightening)" if change_60d < 0 else "rising (easing)"
    print(f"    -> Net liquidity {trend_msg}.")

    print(f"\n[4] CHECKLIST (today)")
    print(f"    {'✅' if check_liq else '❌'} Net Liquidity at/above 2y avg (z={z_score:.2f})")
    print(f"    {'✅' if check_hy else '❌'} HY OAS not in top 40% (pctl={pctl_hy:.1f}%)")
    print(f"    {'✅' if check_move else '❌'} MOVE not in top 30% (pctl={pctl_move:.1f}%)")
    print(f"    {'✅' if check_vix else '❌'} VIX not in top 30% (pctl={pctl_vix:.1f}%)")
    print(f"    {'✅' if check_trend_not_neg else '❌'} Net liquidity trend not sharply negative")

    print(f"\n[5] INTERPRETATION")
    # Interpretazione dinamica basata sul Trend Score
    if trend_score >= 1:
        interp = "Liquidity supportive"
    elif trend_score == 0:
        interp = "Neutral / Transition"
    else:
        interp = "Cross-currents - avoid leverage"
    print(f"    -> {interp}")
    print("="*60)

if __name__ == "__main__":
    data = fetch_data()
    generate_report(data)