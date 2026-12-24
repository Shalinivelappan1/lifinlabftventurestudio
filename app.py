"""
FinTech Venture Studio · Dr. Shalini Velappan, IIM Tiruchirappalli · LiFin Lab
One startup, one shared company file, from the Pitch Panel role-play to an investment decision.
Fictional companies and illustrative figures, for education only.
"""
import json, re, io, math, hashlib
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy.optimize import brentq

st.set_page_config(page_title="FinTech Venture Studio", page_icon="🚀", layout="wide")

NAVY, ORG, GRN, RED, GREY, TEAL, PUR = "#213F9A", "#B05C1A", "#1E7A45", "#B23A48", "#5B6075", "#1F7F8C", "#5E3C8C"

# Paste the peer-review form's student link here after running createPeerReviewForm (leave "" to hide the button).
PEER_FORM_URL = ""

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Patrick+Hand&display=swap');
h1, h2, h3 {{ color:{NAVY}; }}
div[data-testid="stMetricValue"] {{ color:{NAVY}; }}
.sticky {{font-family:'Patrick Hand','Comic Sans MS','Segoe Print',cursive; font-size:1.22rem; line-height:1.35;
  color:#2b2b2b; padding:14px 18px 16px 18px; margin:10px 6px 16px 6px; border-radius:3px;
  box-shadow:3px 5px 10px rgba(0,0,0,0.18); position:relative;}}
.sticky:before {{content:''; position:absolute; top:-9px; left:50%; width:70px; height:18px; margin-left:-35px;
  background:rgba(255,255,255,0.55); box-shadow:0 1px 2px rgba(0,0,0,0.12); transform:rotate(-2deg);}}
.s-yel {{background:#FFF59D; transform:rotate(-1deg);}}
.s-pink {{background:#F8BBD0; transform:rotate(1.2deg);}}
.s-blue {{background:#BBDEFB; transform:rotate(-0.8deg);}}
.s-grn {{background:#C8E6C9; transform:rotate(0.9deg);}}
.s-org {{background:#FFE0B2; transform:rotate(-1.3deg);}}
.s-big {{font-size:1.35rem;}}
.pin-title {{font-family:'Patrick Hand',cursive; font-size:1.55rem; color:{NAVY}; margin:4px 0 0 4px;}}
.howto {{background:#EEF1FA; border-left:6px solid {NAVY}; padding:10px 16px; border-radius:6px; margin:4px 0 12px 0; font-size:1.02rem;}}
.big-note {{background:#FCEBDD; border-left:6px solid #E8893A; padding:12px 16px; border-radius:6px; font-size:1.05rem; margin:8px 0;}}
.ok-note {{background:#E6F4EC; border-left:6px solid {GRN}; padding:12px 16px; border-radius:6px; font-size:1.05rem; margin:8px 0;}}
.warn-note {{background:#FBE9EC; border-left:6px solid {RED}; padding:12px 16px; border-radius:6px; font-size:1.05rem; margin:8px 0;}}
.next {{background:#E3F3F4; border-radius:6px; padding:8px 14px; margin-top:18px; font-size:1.0rem;}}
.footer {{color:#666; font-size:0.85rem; margin-top:30px;}}
</style>"""
st.markdown(CSS, unsafe_allow_html=True)


# ------------------------------------------------------------------ credit and access gate
CREDIT = "Developed & designed by Prof. Shalini Velappan, IIM Tiruchirappalli"
# The access code is not stored in plain text. To change it without editing this file, add a secret on
# Streamlit Cloud (App → Settings → Secrets):   ACCESS_CODE = "YOURCODE"
_DEFAULT_CODE_HASH = "33acc0a1237563979db6e91699bcc74d38a071c467f88308f1e84c005009e30b"


def _code_ok(entered):
    entered = (entered or "").strip().upper()
    try:
        secret = st.secrets.get("ACCESS_CODE", None)
    except Exception:
        secret = None
    if secret:
        return entered == str(secret).strip().upper()
    return hashlib.sha256(entered.encode()).hexdigest() == _DEFAULT_CODE_HASH


def credit_html(size="0.95rem"):
    return (f"<div style='font-size:{size}; color:{GREY}; margin:-6px 0 10px 0; line-height:1.35;'>"
            f"{CREDIT}<br><span style='font-size:0.85em;'>LiFin Lab</span></div>")


if not st.session_state.get("access_ok"):
    st.markdown("<div style='height:6vh'></div>", unsafe_allow_html=True)
    _l, _m, _r = st.columns([1, 1.4, 1])
    with _m:
        st.markdown("<h1 style='margin-bottom:0;'>🚀 FinTech Venture Studio</h1>", unsafe_allow_html=True)
        st.markdown(credit_html("1.05rem"), unsafe_allow_html=True)
        st.markdown("From a pitch to an investment decision: market, adoption, valuation, regulation, risk and judgement, in one studio.")
        with st.form("gate"):
            code = st.text_input("Access code", type="password", placeholder="Enter the code shared by your instructor")
            go_ = st.form_submit_button("Enter the studio", type="primary", width="stretch")
        if go_:
            if _code_ok(code):
                st.session_state.access_ok = True
                st.rerun()
            else:
                st.error("That code is not right. Check with your instructor.")
        st.caption("Fictional companies and illustrative figures, for education only.")
    st.stop()


from streamlit.delta_generator import DeltaGenerator as _DG
_metric0 = _DG.metric
def _metric(self, label, value, delta=None, *a, **k):
    """Text deltas such as 'below target' get no arrow; numeric deltas keep theirs."""
    if isinstance(delta, str) and not re.match(r"^\s*[+\-−]?\s*[\d.]", delta): k.setdefault("delta_arrow", "off")
    return _metric0(self, label, value, delta, *a, **k)
_DG.metric = _metric
st.metric = lambda *a, **k: _metric(st._main, *a, **k)


def sticky(text, color="yel", big=False):
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    st.markdown(f"<div class='sticky s-{color}{' s-big' if big else ''}'>{text}</div>", unsafe_allow_html=True)


def note(text, kind="big"):
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    st.markdown(f"<div class='{kind}-note'>{text}</div>", unsafe_allow_html=True)


def howto(do, why, record):
    st.markdown(f"<div class='howto'><b>What you'll do:</b> {do}<br><b>Why it matters:</b> {why}<br>"
                f"<b>What to record:</b> {record}</div>", unsafe_allow_html=True)


def nextstep(t):
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    st.markdown(f"<div class='next'>➡️ <b>Next:</b> {t}</div>", unsafe_allow_html=True)


def cr(x, d=2):
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return "–"
    return f"₹{x:,.{d}f} cr"


def lakh(x, d=1):
    return f"₹{x:,.{d}f} lakh"


def pct(x, d=1):
    return f"{x * 100:.{d}f}%"


def inr_int(n):
    """Indian digit grouping for whole numbers: 12,34,567."""
    n = int(round(n)); s = str(abs(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        head = re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", head)
        s = head + "," + tail
    return ("-" if n < 0 else "") + s


# ------------------------------------------------------------------ the four startups (simulation figures)
# Money: monthly flows in ₹ lakh; stocks and valuations in ₹ crore. Market and adoption inputs are illustrative.
PRESETS = {
    "TapRupee": dict(
        cust_now=60000, arpu_now=840.0, y3_rev=60.0, avg_loan=0.0, model="Payments", tagline="Soundbox + QR payments for small merchants, earning from device rental and loan referrals",
        lender=0, rev_m=42.0, var_m=21.0, fixed_m=80.0, cash_l=300.0, pre=40.0, units=60000, unit="merchant",
        book_now=0.0, book_target=0.0, own_de=0.0, cur=5.04, metric="Revenue", y3=60.0, exit_mult=3.0,
        ebit=0.21, dep=0.02, capex=0.02, nwc=0.0075, book_inc=0.0, rate=0.35, g=0.04,
        peer_b=1.40, peer_de=0.20, peer_name="Listed payments company", mult_basis=5.04, mult_lo=2.0, mult_hi=4.0, mult_label="× revenue",
        mc=(25.0, 50.0, 80.0, 2.0, 3.0, 4.0), roi=3.0,
        tam_customers=6.0e7, tam_arpu=1000.0, sam_share=0.30, som_share=0.05, customers_label="small merchants",
        bass_p=0.03, bass_q=0.38, bass_m_share=0.80, pen_now=0.30, win=0.05, arpu_growth=0.10,
        fee=None, bal=None, margin_fee=None, churn=None, cac=None,
        licence="RBI payment aggregator authorisation", ant="Alipay (payments and QR)"),
    "KiranaCredit": dict(
        cust_now=2000, arpu_now=26000.0, y3_rev=10.4, avg_loan=200000.0, model="Lending (NBFC)", tagline="Working-capital loans to kirana stores, underwritten on their sales data",
        lender=1, rev_m=0.0, var_m=0.0, fixed_m=0.0, cash_l=0.0, pre=25.0, units=0, unit="₹100 of loans",
        book_now=40.0, book_target=80.0, own_de=3.0, cur=1.2, metric="Profit", y3=2.4, exit_mult=15.0,
        ebit=0.0, dep=0.0, capex=0.0, nwc=0.0, book_inc=8.0, rate=0.20, g=0.04,
        peer_b=1.60, peer_de=3.0, peer_name="Listed NBFC", mult_basis=10.0, mult_lo=0.25, mult_hi=1.0, mult_label="× book (P/B)",
        mc=(1.6, 2.2, 3.0, 10.0, 15.0, 20.0), roi=3.0,
        tam_customers=1.25e7, tam_arpu=20000.0, sam_share=0.20, som_share=0.03, customers_label="kirana stores",
        bass_p=0.02, bass_q=0.30, bass_m_share=0.60, pen_now=0.05, win=0.02, arpu_growth=0.05,
        fee=None, bal=None, margin_fee=None, churn=None, cac=None,
        licence="RBI NBFC registration and digital lending directions", ant="MYbank and Huabei (small loans)"),
    "NiveshBot": dict(
        cust_now=40000, arpu_now=300.0, y3_rev=6.0, avg_loan=0.0, model="Robo-advice", tagline="Low-cost automated investment advice, charging 0.5% a year on money managed",
        lender=0, rev_m=10.0, var_m=3.0, fixed_m=40.0, cash_l=100.0, pre=15.0, units=40000, unit="customer",
        book_now=0.0, book_target=0.0, own_de=0.0, cur=1.2, metric="Revenue", y3=6.0, exit_mult=5.0,
        ebit=0.30, dep=0.025, capex=0.033333, nwc=0.016667, book_inc=0.0, rate=0.35, g=0.04,
        peer_b=1.30, peer_de=0.10, peer_name="Listed wealth / broking firm", mult_basis=240.0, mult_lo=0.02, mult_hi=0.04, mult_label="share of AUM",
        mc=(3.0, 5.0, 8.0, 3.0, 5.0, 7.0), roi=3.0,
        tam_customers=5.0e7, tam_arpu=300.0, sam_share=0.25, som_share=0.02, customers_label="mutual fund investors",
        bass_p=0.02, bass_q=0.35, bass_m_share=0.50, pen_now=0.10, win=0.03, arpu_growth=0.08,
        fee=0.005, bal=60000.0, margin_fee=0.70, churn=0.25, cac=1200.0,
        licence="SEBI investment adviser registration", ant="Yu'e Bao and Ant Fortune (savings and wealth)"),
    "SurakshaNow": dict(
        cust_now=120000, arpu_now=108.0, y3_rev=9.0, avg_loan=0.0, model="Embedded insurance", tagline="Small insurance covers sold inside online checkouts, as a corporate agent",
        lender=0, rev_m=10.8, var_m=4.0, fixed_m=35.0, cash_l=150.0, pre=18.0, units=20000, unit="policy a month",
        book_now=0.0, book_target=0.0, own_de=0.0, cur=1.296, metric="Revenue", y3=9.0, exit_mult=5.0,
        ebit=0.40, dep=0.022222, capex=0.027778, nwc=0.044444, book_inc=0.0, rate=0.30, g=0.04,
        peer_b=1.10, peer_de=0.0, peer_name="Listed insurance distributor", mult_basis=1.296, mult_lo=4.0, mult_hi=8.0, mult_label="× revenue",
        mc=(4.0, 7.0, 12.0, 3.0, 5.0, 7.0), roi=3.0,
        tam_customers=2.5e8, tam_arpu=108.0, sam_share=0.20, som_share=0.02, customers_label="online shoppers",
        bass_p=0.03, bass_q=0.40, bass_m_share=0.50, pen_now=0.05, win=0.05, arpu_growth=0.05,
        fee=None, bal=None, margin_fee=None, churn=None, cac=None,
        licence="IRDAI corporate agent registration", ant="Ant's insurance platform (cover sold inside the purchase)"),
}
CUSTOM = dict(PRESETS["TapRupee"], model="Your own idea", tagline="Describe your startup in one line", licence="Which licence do you need?",
              ant="Which Ant business is closest?")
DEFAULT_SOURCES = ["Pitch Panel simulation", "Public data (cite it)", "Comparable company", "Our own estimate", "AI suggestion (checked)"]

if "co" not in st.session_state:
    st.session_state.co = dict(PRESETS["TapRupee"]); st.session_state.name = "TapRupee"
    st.session_state.log = {}          # passport: key -> dict(step, label, value, source, why)
    st.session_state.guesses = {}      # predict-then-reveal
    st.session_state.decision = {}
    st.session_state.shocks = []
    st.session_state.role = "Founder"
    st.session_state.team = ""
    st.session_state.stake = {}
    st.session_state.reg = {}
    st.session_state.eco = {}
CO = st.session_state.co


def record(key, step, label, value, fmt="cr"):
    """Write a number to the passport (keeps the student's source and reason if already entered)."""
    old = st.session_state.log.get(key, {})
    st.session_state.log[key] = dict(step=step, label=label, value=value, fmt=fmt,
                                     source=old.get("source", ""), why=old.get("why", ""))


def fmtv(v, f):
    if isinstance(v, str) or f == "txt":
        return str(v)
    if v is None or (isinstance(v, float) and (math.isnan(v) or math.isinf(v))):
        return "–"
    if f == "cr": return cr(v)
    if f == "lakh": return lakh(v)
    if f == "pct": return pct(v)
    if f == "x": return f"{v:.2f}×"
    if f == "mo": return f"{v:.1f} months"
    if f == "int": return inr_int(v)
    if f == "rs": return f"₹{inr_int(v)}"
    if f == "num": return f"{v:.2f}"
    return str(v)


def source_box(key, label="Where does this number come from?"):
    """Assumption discipline: a source dropdown and a one-line reason, saved to the passport."""
    c1, c2 = st.columns([1, 2])
    old = st.session_state.log.get(key, {})
    src = c1.selectbox(label, [""] + DEFAULT_SOURCES, index=([""] + DEFAULT_SOURCES).index(old.get("source", "")) if old.get("source", "") in DEFAULT_SOURCES else 0, key=f"src_{key}")
    why = c2.text_input("Your one-line reason", value=old.get("why", ""), key=f"why_{key}", placeholder="e.g. RBI data on merchants with QR codes, 2025")
    if key in st.session_state.log:
        st.session_state.log[key]["source"] = src; st.session_state.log[key]["why"] = why


def predict(key, question, unit_hint, actual, fmt="cr", tol=0.25):
    """Predict-then-reveal: commit a guess before seeing the answer."""
    g = st.session_state.guesses.get(key)
    with st.container(border=True):
        st.markdown(f"🎯 **Predict first:** {question}")
        c1, c2 = st.columns([1, 1])
        val = c1.number_input(f"Your guess ({unit_hint})", value=float(g["guess"]) if g else 0.0, key=f"g_{key}", format="%.2f")
        conf = c2.slider("How sure are you? (%)", 50, 100, int(g["conf"]) if g else 70, 5, key=f"c_{key}")
        if c1.button("Lock my guess and reveal", key=f"b_{key}"):
            st.session_state.guesses[key] = dict(guess=val, conf=conf, actual=actual, q=question, fmt=fmt)
            g = st.session_state.guesses[key]
        if g:
            g["actual"] = actual
            off = abs(g["guess"] - actual) / max(abs(actual), 1e-9)
            msg = f"Your guess: **{fmtv(g['guess'], fmt)}** · Model: **{fmtv(actual, fmt)}** · You were {off * 100:.0f}% away at {g['conf']}% confidence."
            if off <= tol:
                note("✅ " + msg + " Close. What did you know that made you right?", "ok")
            else:
                note("🤔 " + msg + " Before moving on, write down which assumption you got wrong.", "warn")
            return True
    return False


def disconfirm(q):
    st.markdown(f"<div class='big-note'>🔍 <b>What would make you wrong?</b> {q}</div>", unsafe_allow_html=True)


def concept_notes(items):
    """items: list of dict(t, plain, formula(list of latex), analogy, india, trap)."""
    with st.expander("📌 Concept notes for this step (open if any idea is new)", expanded=False):
        for c in items:
            st.markdown(f"<div class='pin-title'>📌 {c['t']}</div>", unsafe_allow_html=True)
            sticky(c["plain"], "yel", big=True)
            cols = st.columns(3)
            with cols[0]: sticky("💡 " + c["analogy"], "pink")
            with cols[1]: sticky("🇮🇳 " + c["india"], "grn")
            with cols[2]: sticky("⚠️ " + c["trap"], "blue")
            for L in c.get("formula", []):
                st.latex(L)

# ------------------------------------------------------------------ concept library (sticky notes)
C = {
 "tam": dict(t="TAM, SAM and SOM",
   plain="**TAM** is everyone who could ever pay for this kind of product. **SAM** is the part you can actually serve with your product, channels and licence. **SOM** is the part you can realistically win in the next few years against competitors.",
   formula=[r"\text{TAM} = \text{all possible customers} \times \text{revenue per customer per year}",
            r"\text{SAM} = \text{TAM} \times \text{share you can serve} \qquad \text{SOM} = \text{SAM} \times \text{share you can win}"],
   analogy="A dosa stall near a railway station: TAM is everyone in the city who eats breakfast; SAM is everyone passing the station; SOM is the people who'll actually stop at *your* stall.",
   india="India has about 6 crore small businesses, but far fewer have a QR code, a bank account in the firm's name and a smartphone. Each filter shrinks TAM to SAM.",
   trap="Quoting a huge TAM ('the Indian payments market is ₹2,000 lakh crore') as if you could win it. Investors read SOM, and they check it bottom-up."),
 "bass": dict(t="Bass diffusion: how fast do customers adopt?",
   plain="New products spread in an S-curve. A few customers adopt on their own (**innovators, p**: ads, curiosity); most adopt because others already have (**imitators, q**: word of mouth, seeing it at the shop next door). **m** is how many will ever adopt.",
   formula=[r"F(t) = \frac{1 - e^{-(p+q)t}}{1 + \frac{q}{p} e^{-(p+q)t}} \qquad N(t) = m \times F(t)",
            r"\text{Peak adoption year} \approx \frac{\ln(q/p)}{p+q}"],
   analogy="WhatsApp in your family: one cousin joins because it's new (p); then everyone joins because the family group is there (q).",
   india="UPI followed an S-curve: slow in 2016–17, then explosive once shops displayed QR codes and people saw others pay.",
   trap="Using q = 0.9 to make the year-3 number work. Commonly cited average values are about p = 0.03 and q = 0.38; justify anything far above that."),
 "unit": dict(t="Unit economics: contribution, CAC, LTV, break-even",
   plain="**Contribution** is what one unit brings in after its direct costs. **CAC** is the cost of winning a customer. **LTV** is what a customer contributes over their life. **Break-even** volume is how many units pay the fixed costs.",
   formula=[r"\text{LTV} = \frac{\text{yearly contribution per customer}}{\text{churn rate}} \qquad \text{healthy: } \frac{\text{LTV}}{\text{CAC}} \ge 3",
            r"\text{Break-even units} = \frac{\text{fixed costs}}{\text{contribution per unit}}"],
   analogy="A leaking bucket: CAC is the cost of pouring water in; churn is the hole; LTV is how much water you ever hold.",
   india="Quick-commerce and food delivery used ₹100 coupons to win customers who left when the coupons stopped: high CAC, low LTV.",
   trap="Using revenue instead of contribution in LTV, or ignoring churn. Growth with LTV below CAC destroys value faster."),
 "burn": dict(t="Burn, runway and the ask",
   plain="**Burn** is the cash you lose each month (fixed costs minus contribution). **Runway** is how long your cash lasts. Size the **ask** from the months you need to reach the next milestone, plus a buffer.",
   formula=[r"\text{Runway} = \frac{\text{cash}}{\text{monthly burn}} \qquad \text{Ask} = \text{burn} \times 18 \times 1.2 - \text{cash}"],
   analogy="Runway is the fuel gauge; burn is the fuel use; the ask is how much you fill up before the next petrol pump, plus a reserve can.",
   india="In the 2022–23 funding winter many Indian startups cut burn in half overnight, the only lever left when the next round didn't come.",
   trap="Mixing monthly burn with annual revenue, or assuming burn stays flat while hiring to grow."),
 "dilution": dict(t="Pre-money, post-money and dilution",
   plain="**Post-money = pre-money + ask.** The investor's share is the ask divided by post-money. Each later round issues new shares, so every owner's percentage shrinks **by the same proportion**: dilution multiplies.",
   formula=[r"\text{Investor's share} = \frac{\text{ask}}{\text{pre} + \text{ask}} \qquad \text{Founders after rounds} = \text{stake} \times (1-d_1)(1-d_2)"],
   analogy="A pizza cut again each round: you keep the same fraction of each new cut, so your slice shrinks by a percentage of itself.",
   india="Indian VCs usually invest through compulsorily convertible preference shares (CCPS) with a liquidation preference: they get their money back first if the exit is small.",
   trap="Dividing by pre-money, or subtracting: two 20% rounds leave 64%, not 60%."),
 "tadka": dict(t="Free cash flow: the TADKA steps",
   plain="**T**ax the operating profit (EBIT × (1 − t)), **A**dd back depreciation, **D**educt capex, **K**eep cash in working capital (subtract its increase), **A**rrive at free cash flow. A lender is valued on cash to shareholders: profit minus the equity it must keep to grow its loan book.",
   formula=[r"\text{FCF} = \text{EBIT}(1-t) + \text{Dep} - \text{Capex} - \Delta\text{NWC}",
            r"\text{Lender: FCFE} = \text{profit} - \frac{\text{increase in loan book}}{1 + D/E}"],
   analogy="TADKA is the tempering: the same five moves in the same order, every time, or the dish tastes wrong.",
   india="Indian NBFCs grow their books fast, so their profit is often far higher than the cash they can pay out.",
   trap="Using EBITDA as cash, or subtracting interest in the cash flow (funding belongs in the discount rate)."),
 "dal": dict(t="The discount rate: dal and tadka",
   plain="The **plain dal** is the business's own risk: its asset beta. **Debt is the tadka**: it adds kick for shareholders. Your bowl, the equity beta, goes into CAPM. Startups then add a **premium** for failure odds and shares that can't easily be sold.",
   formula=[r"\beta_A = \frac{\beta_E}{1 + (1-t) D/E} \qquad \beta_E = \beta_A \left[1 + (1-t) D/E\right]",
            r"K_e = R_f + \beta_E \times \text{market premium} \qquad \text{startup rate} \approx K_e + \text{premium}"],
   analogy="Compare dals, not tadkas: two restaurants' dal may be identical; one just adds more ghee and chilli.",
   india="A listed NBFC's equity beta looks high, but most of it is tadka (debt): its plain dal is modest.",
   trap="Using a peer's equity beta without removing its debt, or thinking CAPM alone explains a 35% startup rate."),
 "dcf": dict(t="DCF and the terminal value",
   plain="A DCF discounts each year's free cash flow to today and adds a **terminal value** for everything after the forecast. For startups, most of the value sits in the terminal value, so the DCF mainly tests your long-run assumptions.",
   formula=[r"\text{Value} = \sum_{t=1}^{n} \frac{FCF_t}{(1+r)^t} + \frac{TV}{(1+r)^n} \qquad TV = \frac{FCF_n (1+g)}{r-g}"],
   analogy="Valuing a mango sapling: almost all the value is in fruit years you can't see yet.",
   india="Analysts valuing Indian fintech IPOs often show 70–90% of value in the terminal period.",
   trap="Trusting a terminal value when r − g is small: halving the gap doubles it."),
 "vc": dict(t="The VC method: compound forward, discount back",
   plain="Project the year-3 metric, multiply by an exit multiple to get the exit value, then divide by the return the investor needs. Subtract the ask to get pre-money. Investors need high returns because most startups fail.",
   formula=[r"\text{Post} = \frac{\text{year-3 metric} \times \text{exit multiple}}{\text{required money multiple}} \qquad \text{Pre} = \text{Post} - \text{ask}",
            r"\text{CAGR} = \left(\frac{\text{end}}{\text{start}}\right)^{1/n} - 1"],
   analogy="Snowball downhill (compounding), then the same film played backwards (discounting).",
   india="Seed investors in India often aim for 10× or more on each deal, because most of their bets return little.",
   trap="Straight-line growth, or forgetting to subtract the ask from post-money."),
 "mult": dict(t="Multiples and comparables",
   plain="Value = a metric × what the market pays per unit of that metric for similar firms. Small, private, early companies take a **discount** of 30–70% on listed multiples.",
   formula=[r"\text{Value} = \text{metric} \times \text{peer multiple} \times (1 - \text{discount})"],
   analogy="Pricing a flat by the rate per square foot next door: fine only if it's the same kind of building on the same street.",
   india="Revenue multiples for Paytm, Pine Labs and PB Fintech have swung widely since listing: a multiple is a mood as much as a fact.",
   trap="Borrowing the most flattering peer without a discount."),
 "pb": dict(t="Lenders: return on equity and price-to-book",
   plain="A lender is worth about its book when its return on equity equals its cost of equity. Above that it earns a premium; below it, growth destroys value.",
   formula=[r"\text{Justified P/B} = \frac{ROE - g}{K_e - g} \qquad ROE = ROA \times (1 + D/E) \times (1 - t)"],
   analogy="A shop that earns less than the interest on the money tied up in it is worth less than that money.",
   india="Private banks with high ROE trade well above book; lenders with low ROE have traded below book.",
   trap="Valuing a lender on revenue: most of its interest is paid away to its own lenders and lost to bad loans."),
 "score": dict(t="Scorecard and Berkus: valuing before revenue",
   plain="Before there are numbers, investors use judgement. **Scorecard:** average seed pre-money × weighted scores against an average deal. **Berkus:** a fixed amount for each milestone reached.",
   formula=[r"\text{Scorecard value} = \text{average seed pre-money} \times \sum (\text{weight} \times \text{score})"],
   analogy="A matrimonial biodata: you judge on education and family before you can see the bank statements.",
   india="Indian angel networks often use scorecard-style checklists at the pre-revenue stage.",
   trap="Using a scorecard once real numbers exist: it can't see unit economics or a loan book."),
 "mc": dict(t="Monte Carlo simulation: risk as a spread",
   plain="Give each shaky input a range (lowest, most likely, highest), let the computer draw thousands of possible futures, and read the spread. This measures **risk**: variability with probabilities we can estimate from stated ranges. A regulator's yes or no is different: a gate, not a probability to average.",
   formula=[r"P(\text{value} \ge \text{ask}) = \frac{\text{runs with value} \ge \text{ask}}{\text{all runs}}"],
   analogy="Asking 10,000 parallel versions of your company to live the next three years, and counting how many end up worth the price.",
   india="Indian banks use the same method for market risk (VaR) and stress tests.",
   trap="Treating 10,000 runs as accuracy: the output is only as good as the ranges you typed."),
 "tornado": dict(t="Sensitivity: which assumption moves value most?",
   plain="Change one input at a time (for example ±20%) and see how far value moves. The longest bar is the assumption you must defend with evidence.",
   formula=[r"\text{Swing} = \text{value at high input} - \text{value at low input}"],
   analogy="Checking which leg of a wobbly table is shortest before you start sanding.",
   india="Credit committees ask 'what if sales fall 20%?' before approving a loan: the same idea.",
   trap="Changing several inputs at once and not knowing which one did the damage."),
 "reg": dict(t="Regulation: gate, cost or moat?",
   plain="A licence can be a **gate** (no licence, no business), a **cost** (capital, compliance staff, months of waiting) or a **moat** (once you have it, rivals find it hard to follow). Most fintechs face all three.",
   formula=[r"\text{Runway with compliance} = \frac{\text{cash}}{\text{burn} + \text{compliance cost}}"],
   analogy="A driving licence: without it you can't drive (gate); getting it takes time and fees (cost); a commercial permit keeps casual drivers out (moat).",
   india="RBI barred Paytm Payments Bank from taking new deposits from March 2024 after persistent non-compliance: a gate closing on a live business.",
   trap="Treating regulation as a probability to simulate, or as an obstacle to 'move fast' around."),
 "net": dict(t="Network effects and multi-homing",
   plain="**Network effects:** each new user makes the product more valuable to others. **Multi-homing:** users and merchants use several apps at once. Where switching costs nothing, network effects don't make a monopoly.",
   formula=[r"\text{Moat strength} \approx \text{network effects} + \text{data advantage} + \text{switching costs} - \text{multi-homing}"],
   analogy="Shops display one UPI QR code that works with every app: the network belongs to everyone.",
   india="WeChat Pay caught Alipay in China; in India PhonePe and Google Pay overtook Paytm on UPI.",
   trap="Assuming the first mover wins everything."),
 "void": dict(t="Institutional voids",
   plain="Markets need institutions that make strangers willing to deal: safe payments, credit records, intermediaries, courts. Where they're missing (voids), fintechs can fill them, until the state or the banks do.",
   formula=[],
   analogy="A village with no bridge: the first ferry makes money until the government builds the bridge.",
   india="UPI (payments), Aadhaar (identity) and account aggregators (data) filled voids that Indian fintechs used to profit from.",
   trap="Pitching a void that public infrastructure is already filling."),
 "stake": dict(t="Stakeholders: power and interest",
   plain="Map each stakeholder by **power** (can they stop you?) and **interest** (do they care?). High power, high interest: manage closely. Know what each wants and what each fears.",
   formula=[],
   analogy="A wedding: the elders have power, the cousins have interest; you need both on your side.",
   india="In fintech, RBI, SEBI or IRDAI, partner banks, NPCI, investors and, increasingly, politicians all hold power.",
   trap="Treating the regulator as the only stakeholder that matters."),
 "ff": dict(t="Football field and the decision",
   plain="Put every method's range on one chart and mark the ask. The decision has three parts: **amount**, **price**, and **conditions**. The regulator's verdict is a gate.",
   formula=[],
   analogy="A cricket captain reading five fielders' positions before setting the field.",
   india="Indian VCs often write conditions into term sheets: milestones, board seats, a co-lending partner signed.",
   trap="Choosing the highest method as 'the value'."),
 "term": dict(t="Term sheet basics: liquidation preference",
   plain="Investors usually get preference shares: on a sale, they take their money back **first** (1× preference) before founders get anything. In a small exit, founders can get little even with a big stake.",
   formula=[r"\text{Investor gets } \max(\text{1× investment}, \text{share} \times \text{exit}) \text{ (non-participating)}"],
   analogy="At a group dinner, whoever paid the advance gets reimbursed before the bill is split.",
   india="Indian VC rounds use compulsorily convertible preference shares (CCPS) with liquidation preferences as standard.",
   trap="Looking only at ownership %, not at who gets paid first."),
}

# ------------------------------------------------------------------ the model (one function, used by every tab)
RF, ERP = 0.07, 0.07
SCORE_W = [("Team", 0.30), ("Market size", 0.25), ("Product", 0.15), ("Competition", 0.10), ("Sales channels", 0.10), ("Need for more funding", 0.05), ("Other", 0.05)]


def bass_F(t, p, q):
    e = np.exp(-(p + q) * np.asarray(t, dtype=float))
    return (1 - e) / (1 + (q / p) * e)


def bass_t0(n0, m, p, q):
    F = min(max(n0 / m, 1e-9), 0.999)
    x = (1 - F) / (1 + F * q / p)
    return -math.log(x) / (p + q)


def bass_path(c, q=None, win=None, years=10):
    """Category adoption follows Bass on the serviceable market; the startup wins a share of NEW adopters."""
    q = c["bass_q"] if q is None else q; p = c["bass_p"]; win = c["win"] if win is None else win
    m = c["tam_customers"] * c["sam_share"] * c["bass_m_share"]
    F0 = min(max(c["pen_now"], 1e-6), 0.98)
    t0 = bass_t0(F0 * m, m, p, q)
    t = np.arange(0, years + 1)
    Ncat = m * bass_F(t0 + t, p, q); Ncat0 = Ncat[0]
    cust = c["cust_now"] + win * (Ncat - Ncat0)
    arpu = c["arpu_now"] * (1 + c["arpu_growth"]) ** t
    rev = cust * arpu / 1e7
    new = np.diff(Ncat, prepend=Ncat0)
    return dict(t=t, Ncat=Ncat, cust=cust, rev=rev, m=m, t0=t0, arpu=arpu, new=new)


def q_needed(c):
    """Imitation rate q that makes year-3 revenue equal the founders' year-3 revenue (other inputs fixed)."""
    f = lambda q: bass_path(c, q=q, years=3)["rev"][3] - c["y3_rev"]
    try:
        if f(0.01) > 0: return 0.01
        if f(3.0) < 0: return None
        return brentq(f, 0.01, 3.0)
    except Exception:
        return None


def win_needed(c):
    """Share of new category adopters the startup must win to hit the founders' year-3 revenue."""
    b = bass_path(c, years=3)
    need_cust = c["y3_rev"] * 1e7 / b["arpu"][3]
    dN = b["Ncat"][3] - b["Ncat"][0]
    return (need_cust - c["cust_now"]) / dN if dN > 0 else float("nan")


def compute(c):
    d = {}
    t = 0.25
    d["contrib"] = c["rev_m"] - c["var_m"]
    d["burn"] = 0.0 if c["lender"] else c["fixed_m"] - d["contrib"]
    d["runway"] = (c["cash_l"] / d["burn"]) if d["burn"] > 0 else float("nan")
    if c["lender"]:
        d["ask"] = (c["book_target"] - c["book_now"]) / (1 + c["own_de"])
    else:
        d["ask"] = max(d["burn"] * 18 * 1.2 - c["cash_l"], 0) / 100
    d["post"] = c["pre"] + d["ask"]
    d["share"] = d["ask"] / d["post"] if d["post"] else 0
    d["fnow"] = 1 - d["share"]; d["f3"] = d["fnow"] * 0.8 * 0.8
    d["runway2"] = ((c["cash_l"] + d["ask"] * 100) / d["burn"]) if d["burn"] > 0 else float("nan")
    # units
    if c["units"] and not c["lender"]:
        d["cpu"] = d["contrib"] * 1e5 / c["units"]
        d["be"] = c["fixed_m"] * 1e5 / d["cpu"] if d["cpu"] > 0 else float("inf")
        d["gap"] = d["be"] / c["units"]
    else:
        d["cpu"] = d["be"] = d["gap"] = float("nan")
    if c.get("fee"):
        d["ltv"] = c["bal"] * c["fee"] * c["margin_fee"] / c["churn"]; d["ltvcac"] = d["ltv"] / c["cac"]
        d["payback"] = c["cac"] / (c["bal"] * c["fee"] * c["margin_fee"] / 12)
    else:
        d["ltv"] = d["ltvcac"] = d["payback"] = float("nan")
    # market
    d["tam"] = c["tam_customers"] * c["tam_arpu"] / 1e7
    d["sam"] = d["tam"] * c["sam_share"]; d["som"] = d["sam"] * c["som_share"]
    d["sam_c"] = c["tam_customers"] * c["sam_share"]; d["som_c"] = d["sam_c"] * c["som_share"]
    # growth and VC method
    d["cagr"] = (c["y3"] / c["cur"]) ** (1 / 3) - 1 if c["cur"] > 0 else float("nan")
    d["exit"] = c["y3"] * c["exit_mult"]
    d["pre3"] = d["exit"] / c["roi"] - d["ask"]; d["pre10"] = d["exit"] / 10 - d["ask"]; d["pre50"] = d["exit"] / 1.5 ** 3 - d["ask"]
    # discount rate
    d["ba"] = c["peer_b"] / (1 + (1 - t) * c["peer_de"]); d["be2"] = d["ba"] * (1 + (1 - t) * c["own_de"])
    d["ke"] = RF + d["be2"] * ERP; d["prem"] = c["rate"] - d["ke"]
    # TADKA and DCF
    yrs = np.array([1, 2, 3]); g = (c["y3"] / c["cur"]) ** (1 / 3) if c["cur"] > 0 else 1
    path = c["cur"] * g ** yrs
    if c["lender"]:
        T = path; A = np.zeros(3); D = np.zeros(3); K = -np.full(3, c["book_inc"] / (1 + c["own_de"])); ebit = np.zeros(3)
    else:
        ebit = path * c["ebit"]; T = ebit * (1 - t); A = path * c["dep"]; D = -path * c["capex"]; K = -path * c["nwc"]
    fcf = T + A + D + K
    d["tadka"] = dict(rev=path, ebit=ebit, T=T, A=A, D=D, K=K, fcf=fcf)

    def dcf(r, gg=None, f=fcf):
        gg = c["g"] if gg is None else gg
        if r <= gg: return float("nan")
        pv = sum(f[i] / (1 + r) ** (i + 1) for i in range(3)); tv = f[2] * (1 + gg) / (r - gg)
        return pv + tv / (1 + r) ** 3
    d["dcf_fn"] = dcf
    d["dcf"] = dcf(c["rate"]); d["dcf_lo"] = dcf(c["rate"] + 0.05); d["dcf_hi"] = dcf(c["rate"] - 0.05)
    r = c["rate"]
    d["pv13"] = sum(fcf[i] / (1 + r) ** (i + 1) for i in range(3))
    d["tv"] = fcf[2] * (1 + c["g"]) / (r - c["g"]); d["pvtv"] = d["tv"] / (1 + r) ** 3
    d["tvshare"] = d["pvtv"] / d["dcf"] if d["dcf"] else float("nan")
    if c["lender"]:
        d["dcf_lab"] = dcf(c["rate"], f=path)
    # multiples
    d["mlo"] = c["mult_basis"] * c["mult_lo"]; d["mhi"] = c["mult_basis"] * c["mult_hi"]; d["impl"] = c["pre"] / c["mult_basis"] if c["mult_basis"] else float("nan")
    # Monte Carlo
    rng = np.random.default_rng(2026); n = 10000
    a1, m1, b1, a2, m2, b2 = c["mc"]
    if b1 > a1 and b2 > a2:
        y = rng.triangular(a1, min(max(m1, a1), b1), b1, n); mm = rng.triangular(a2, min(max(m2, a2), b2), b2, n)
        pre = y * mm / c["roi"] - d["ask"]
    else:
        pre = np.full(n, a1 * a2 / c["roi"] - d["ask"])
    d["mc"] = pre; d["p10"], d["p50"], d["p90"] = np.percentile(pre, [10, 50, 90]); d["pask"] = (pre >= c["pre"]).mean()
    return d

# ------------------------------------------------------------------ chart helpers
def fig_base(h=360):
    f = go.Figure(); f.update_layout(height=h, margin=dict(l=10, r=10, t=40, b=10), font=dict(size=15), plot_bgcolor="white",
                                    legend=dict(orientation="h", y=1.12)); f.update_xaxes(showgrid=False); f.update_yaxes(gridcolor="#EEE")
    return f


def is_lender():
    return bool(CO["lender"])


# ------------------------------------------------------------------ 0 · start
def p_start(d):
    st.title("🚀 FinTech Venture Studio")
    st.markdown("#### From the Pitch Panel role-play to an investment decision, one startup at a time")
    note("**How this works.** You pick one startup (or build your own). Every tab uses the same company file, so a number you change in one tab flows into every later tab. "
         "Work from top to bottom in the menu on the left: **basics first, then finance, then the real world, then the decision.** "
         "Each tab asks you to **predict before you see the answer**, to **say where each number comes from**, and to **decide**, not just calculate.")
    c1, c2 = st.columns([1.2, 1])
    with c1:
        st.markdown("### The Pitch Panel")
        st.markdown(f"Four Indian fintech startups are pitching to an **Investment Committee** with ₹15 crore to invest and a **Regulator Panel** that can stop any of them. "
                    f"You are looking at **{st.session_state.name}**: *{CO['tagline']}*.")
        rows = []
        for n, c in PRESETS.items():
            dd = compute(c)
            rows.append([n, c["model"], cr(dd["ask"]), cr(c["pre"]), pct(dd["share"]), c["licence"]])
        st.dataframe(pd.DataFrame(rows, columns=["Startup", "Business", "Ask", "Pre-money asked", "Investor's share", "Licence needed"]), hide_index=True, width="stretch")
    with c2:
        st.markdown("### Your role")
        st.session_state.role = st.radio("Play the startup as…", ["Founder", "Investment Committee member", "Regulator Panel member"],
                                         index=["Founder", "Investment Committee member", "Regulator Panel member"].index(st.session_state.role), key="role_r")
        tips = {"Founder": "You must defend every number. Look for the weakest assumption before the panel does.",
                "Investment Committee member": "You decide amount, price and conditions. Look for the number that would make you say no.",
                "Regulator Panel member": "You decide whether the business may operate. Look for who loses when things go wrong."}
        sticky(tips[st.session_state.role], "yel")
        st.session_state.team = st.text_input("Team name (appears on your passport)", value=st.session_state.team)
    st.markdown("### 🎯 Your gut call, before any analysis")
    st.caption("You'll compare this with your final decision at the end. There is no right answer yet.")
    gc = st.session_state.decision.get("gut", {})
    a, b, c3 = st.columns(3)
    inv = a.radio("Would you invest at the price asked?", ["Yes", "No", "Only at a lower price"], index=["Yes", "No", "Only at a lower price"].index(gc.get("inv", "Only at a lower price")), key="gut_inv")
    val = b.number_input("What do you think it's worth today? (pre-money, ₹ cr)", value=float(gc.get("val", CO["pre"])), key="gut_val")
    conf = c3.slider("How sure are you? (%)", 50, 100, int(gc.get("conf", 60)), 5, key="gut_conf")
    if st.button("Save my gut call"):
        st.session_state.decision["gut"] = dict(inv=inv, val=val, conf=conf); st.success("Saved. Now work through the tabs.")
    with st.expander("🧭 The route through the studio (and the skills each part trains)"):
        st.markdown("""
| Part | Tabs | You practise |
|---|---|---|
| **Basics** | Business model · Market size · Adoption | Asking *who pays and why*, estimating from the bottom up |
| **Finance** | Runway and ask · Free cash flow · Discount rate · Valuation · Risk | Building numbers you can defend; seeing ranges, not points |
| **Real world** | Regulation · Ecosystem · Stakeholders · Ant lens · Shock cards | Judgement under rules, rivals and surprises |
| **Decide** | Decision · Passport | Committing to amount, price and conditions, and defending them |
""")
    nextstep("open **🗂 Company file** to check your startup's inputs, or go straight to **1 · Business model**.")


# ------------------------------------------------------------------ company file
FIELDS = [
 ("Basics", [("model", "Business model", "txt"), ("tagline", "One-line description", "txt"), ("lender", "Is it a lender? (1 = yes, 0 = no)", "int"),
             ("licence", "Licence needed", "txt"), ("ant", "Closest Ant Financial business", "txt")]),
 ("Monthly money (₹ lakh)", [("rev_m", "Revenue a month", "f"), ("var_m", "Variable costs a month", "f"), ("fixed_m", "Fixed costs a month", "f"), ("cash_l", "Cash today (₹ lakh)", "f")]),
 ("Units and customers", [("units", "Units today (for contribution per unit)", "int"), ("unit", "Name of the unit", "txt"), ("cust_now", "Customers today", "int"), ("arpu_now", "Revenue per customer per year (₹)", "f")]),
 ("The deal", [("pre", "Pre-money asked (₹ cr)", "f"), ("roi", "Investor's required money multiple (×)", "f")]),
 ("Lender only", [("book_now", "Loan book today (₹ cr)", "f"), ("book_target", "Loan book target (₹ cr)", "f"), ("own_de", "Own debt ÷ equity", "f"), ("book_inc", "Yearly loan book increase (₹ cr)", "f")]),
 ("Forecast", [("cur", "Metric today (₹ cr a year: revenue, or profit for a lender)", "f"), ("metric", "Which metric", "txt"), ("y3", "Metric in year 3 (₹ cr)", "f"),
               ("y3_rev", "Founders' year-3 revenue (₹ cr)", "f"), ("exit_mult", "Exit multiple on the year-3 metric (×)", "f")]),
 ("Free cash flow (share of revenue)", [("ebit", "EBIT margin", "f"), ("dep", "Depreciation", "f"), ("capex", "Capex", "f"), ("nwc", "Increase in working capital", "f")]),
 ("Discount rate", [("rate", "Discount rate used (decimal, e.g. 0.35)", "f"), ("g", "Terminal growth (decimal)", "f"), ("peer_name", "Listed peer", "txt"),
                    ("peer_b", "Peer's equity beta", "f"), ("peer_de", "Peer's debt ÷ equity", "f")]),
 ("Multiples", [("mult_basis", "Metric for the multiple (₹ cr)", "f"), ("mult_label", "Multiple type", "txt"), ("mult_lo", "Low multiple (after discount)", "f"), ("mult_hi", "High multiple (after discount)", "f")]),
 ("Market and adoption", [("customers_label", "Who are the customers?", "txt"), ("tam_customers", "All possible customers (count)", "f"), ("tam_arpu", "Revenue per customer per year at maturity (₹)", "f"),
                          ("sam_share", "Share you can serve (SAM ÷ TAM)", "f"), ("som_share", "Share you can win in 3 years (SOM ÷ SAM)", "f"),
                          ("bass_p", "Bass p (innovators)", "f"), ("bass_q", "Bass q (imitators)", "f"), ("bass_m_share", "Share of SAM that will ever adopt", "f"),
                          ("pen_now", "Share of those already adopted today", "f"), ("win", "Your share of new adopters", "f"), ("arpu_growth", "Yearly growth in revenue per customer", "f")]),
]


# What each input means: (plain meaning, tabs that use it, sensible range or check)
PARAM = {
 "model": ("The kind of fintech: payments, lending, robo-advice, insurance or your own.", "0, 1, 15", "Pick the closest; it sets the fraud risks in tab 15."),
 "tagline": ("One sentence: who pays, for what.", "0, 1", "If you can't say it in one line, the pitch isn't ready."),
 "lender": ("1 if the startup lends from its own balance sheet (an NBFC); 0 otherwise. Lenders are valued on book value and need equity to grow.", "1, 6, 7, 11", "0 or 1"),
 "licence": ("The regulatory permission the startup needs before it can operate.", "14", "Name the regulator: RBI, SEBI or IRDAI."),
 "ant": ("The closest Ant Financial business, for comparison.", "20", "Text"),
 "rev_m": ("Revenue earned in a month today.", "1, 2, 7", "₹ lakh a month. 1 crore = 100 lakh."),
 "var_m": ("Costs that rise with every unit sold (partner fees, SMS, device cost, payment network charges).", "1, 2, 7", "Must be below revenue, or each sale loses money."),
 "fixed_m": ("Costs that stay the same whatever the volume (salaries, rent, tech, compliance).", "1, 6, 7", "₹ lakh a month."),
 "cash_l": ("Money in the bank today.", "6, 7", "₹ lakh. Runway = cash ÷ monthly burn."),
 "units": ("How many units (merchants, customers, policies) the monthly revenue comes from.", "1", "Used for contribution per unit and break-even volume."),
 "unit": ("What one unit is called.", "1", "Text, singular: merchant, customer, policy a month."),
 "cust_now": ("Paying customers today.", "3, 5, 6", "Starting point of the adoption curve and of the three-year plan."),
 "arpu_now": ("Average revenue per customer per year (ARPU).", "2, 3, 5, 6", "₹ a year. Check: customers × ARPU ≈ annual revenue."),
 "pre": ("The valuation the founders ask for before the new money comes in.", "0, 7, 8, 11, 22", "₹ crore. Post-money = pre-money + ask."),
 "roi": ("The money multiple the investor needs on this deal (VC method).", "11, 12", "Early-stage VCs often target 3× to 10×."),
 "book_now": ("Loans outstanding today (lenders only).", "6, 7, 11", "₹ crore."),
 "book_target": ("Loan book the lender wants to reach with this round.", "7", "₹ crore. The ask = (target − today) ÷ (1 + debt ÷ equity)."),
 "own_de": ("How many rupees the lender borrows for each rupee of equity.", "6, 7, 10", "NBFCs often run about 2× to 5×."),
 "book_inc": ("Equity-funded growth in the loan book each year, used for the lender's free cash flow.", "9", "₹ crore a year."),
 "cur": ("The valuation metric today: annual revenue, or profit for a lender.", "9, 11", "₹ crore a year. Check: monthly revenue × 12 ÷ 100."),
 "metric": ("Which metric the multiple and VC method use.", "11", "Revenue or Profit."),
 "y3": ("The metric in year 3, used by the VC method and the forecast. Tab 9 can replace it with the adoption model's figure.", "9, 11, 12", "₹ crore. Compare with SOM in tab 4."),
 "y3_rev": ("The founders' own year-3 revenue projection, kept for comparison.", "5, 9", "₹ crore. Tab 5 shows what it takes to reach it."),
 "exit_mult": ("The multiple a buyer would pay on the year-3 metric at exit.", "11, 12", "Use listed peers' multiples, after a discount."),
 "ebit": ("Operating profit as a share of revenue, in the forecast.", "9", "Decimal: 0.21 = 21%. Tab 6 checks whether it is reachable."),
 "dep": ("Depreciation as a share of revenue (added back to cash flow).", "9", "Decimal, usually small for software firms."),
 "capex": ("Spending on devices, servers and software as a share of revenue.", "6, 9", "Decimal. Soundbox businesses spend more than pure apps."),
 "nwc": ("Extra working capital needed as revenue grows, as a share of revenue.", "6, 9", "Decimal."),
 "rate": ("The discount rate for the DCF: the investor's required return, including startup risk.", "9, 11, 19", "Early-stage startups: 25% to 50%. Must be above the CAPM rate in tab 10."),
 "g": ("Growth for ever after year 3, in the terminal value.", "11", "Decimal, 3% to 5%. Must be well below the discount rate."),
 "peer_name": ("A listed company whose risk is closest to this business.", "10", "Text"),
 "peer_b": ("The peer's equity beta: how much its share price moves with the market.", "10", "Usually 0.8 to 1.8."),
 "peer_de": ("The peer's debt ÷ equity, used to remove its borrowing from the beta.", "10", "Decimal."),
 "mult_basis": ("The metric the multiple is applied to today (revenue, book value or AUM).", "11", "₹ crore."),
 "mult_label": ("What the multiple is on.", "11", "× revenue, × book (P/B) or share of AUM."),
 "mult_lo": ("Low end of the multiple, after a discount for size and risk.", "11", "Below listed peers' multiples."),
 "mult_hi": ("High end of the multiple.", "11", "Must be above the low end."),
 "customers_label": ("Who the customers are, in plural.", "2, 4", "Text: small merchants, kirana stores…"),
 "tam_customers": ("Everyone who could ever pay for this, in India.", "4, 5", "A count. Cite a source: RBI, census, industry reports."),
 "tam_arpu": ("Revenue per customer per year once the market is mature.", "4", "₹ a year."),
 "sam_share": ("Share of the TAM the startup can actually serve (reach, licence, product fit).", "4, 5", "Decimal, between 0 and 1."),
 "som_share": ("Share of the SAM the startup can win within 3 years.", "4", "Decimal; above 0.10 needs strong evidence."),
 "bass_p": ("Innovation rate: the share of remaining adopters who join on their own each year.", "5", "Typically 0.01 to 0.03."),
 "bass_q": ("Imitation rate: how strongly adoption spreads by word of mouth.", "5", "Typically 0.3 to 0.5; above 1 is extraordinary."),
 "bass_m_share": ("Share of the SAM that will ever adopt this kind of product.", "5", "Decimal, between 0 and 1."),
 "pen_now": ("Share of those eventual adopters who have already adopted (from anyone).", "5", "Decimal; sets where on the S-curve the category is today."),
 "win": ("Share of the new adopters this startup wins, against competitors.", "5", "Decimal; a newcomer rarely wins more than 0.05 to 0.10."),
 "arpu_growth": ("How fast revenue per customer grows each year (price rises, more products).", "5, 6", "Decimal, e.g. 0.10."),
}

MODEL_MAP = [
    ("Unit economics", "Revenue, variable and fixed costs, units", "Contribution, burn, break-even volume", "1"),
    ("Go-to-market and retention", "ARPU, margin, CAC by channel, churn", "CAC payback, LTV, LTV ÷ CAC", "2, 3"),
    ("Market sizing", "All customers, ARPU at maturity, SAM and SOM shares", "TAM, SAM, SOM (₹ crore)", "4"),
    ("Bass diffusion", "SAM, p, q, share that adopts, share adopted today, your win share", "Customers and revenue each year", "5"),
    ("Three-year plan", "Revenue path, margin, CAC, churn, fixed-cost growth", "EBITDA, cash trough, extra money needed", "6"),
    ("Runway and dilution", "Cash, burn (or loan book for lenders), pre-money", "Ask, investor's share, founders after later rounds", "7, 8"),
    ("Free cash flow (TADKA)", "Year-3 metric, margins, capex, working capital", "Free cash flow for years 1–3", "9"),
    ("Discount rate (dal and tadka)", "Peer beta, peer debt ÷ equity, own debt ÷ equity", "CAPM cost of equity vs the rate used", "10"),
    ("Valuation", "Free cash flow, rate, growth, multiples, investor multiple", "VC, multiples, DCF, scorecard, P/B values", "11"),
    ("Exits, risk and judgement", "Exit values, Monte Carlo ranges, scores", "Expected multiple, value spread, decision", "12–22"),
]


LABEL = {k: lab for _, flds in FIELDS for k, lab, _ in flds}


def file_checks(c):
    """Sanity checks on the company file: returns a list of (level, message)."""
    out = []
    if not c["lender"]:
        if c["var_m"] >= c["rev_m"] > 0: out.append(("warn", "Variable costs are at least revenue: every sale loses money."))
        if c["rev_m"] > 0 and c["cur"] > 0 and abs(c["rev_m"] * 12 / 100 - c["cur"]) / c["cur"] > 0.15:
            out.append(("warn", f"Monthly revenue × 12 = {cr(c['rev_m'] * 12 / 100)}, but 'metric today' is {cr(c['cur'])}. Are they consistent?"))
        if c["cust_now"] > 0 and c["cur"] > 0 and abs(c["cust_now"] * c["arpu_now"] / 1e7 - c["cur"]) / c["cur"] > 0.25:
            out.append(("warn", f"Customers × ARPU = {cr(c['cust_now'] * c['arpu_now'] / 1e7)}, not close to today's revenue of {cr(c['cur'])}."))
    for k in ["sam_share", "som_share", "bass_m_share", "pen_now", "win"]:
        if not 0 <= c[k] <= 1: out.append(("warn", f"'{LABEL.get(k, k)}' must be between 0 and 1 (it is {c[k]:.2f})."))
    if c["g"] >= c["rate"]: out.append(("warn", "Terminal growth is not below the discount rate: the DCF breaks."))
    if c["mult_lo"] > c["mult_hi"]: out.append(("warn", "The low multiple is above the high multiple."))
    if c["bass_q"] > 1: out.append(("warn", "Bass q above 1 means extraordinary word of mouth. What is your evidence?"))
    if c["som_share"] > 0.10: out.append(("warn", "Winning more than 10% of the serviceable market in 3 years needs strong evidence."))
    if c["rate"] < 0.20 and not c["lender"]: out.append(("warn", "A discount rate below 20% is low for an early-stage startup."))
    lo, ml, hi, mlo, mml, mhi = c["mc"]
    if not (lo <= ml <= hi and mlo <= mml <= mhi): out.append(("warn", "Monte Carlo ranges must run lowest ≤ most likely ≤ highest."))
    return out


def p_file(d):
    st.header("🗂 Company file")
    howto("check or change the inputs every tab uses. Choose **Build your own** in the sidebar to start from a blank-ish template.",
          "every later number depends on these. A wrong input here is a wrong valuation later.",
          "for each input you change, note its source in the tab where it matters (the passport collects them).")
    concept_notes([C["file"]])
    if st.session_state.name == "Build your own":
        note("**Build your own:** replace the TapRupee template values with your startup's. Keep units consistent: monthly flows in ₹ lakh, values in ₹ crore.", "ok")
    else:
        st.caption("These are the Pitch Panel simulation figures, plus illustrative market and cost inputs you may replace with your own evidence (blue sticky notes in each tab say which).")

    with st.expander("🧭 How the model fits together (open this first)", expanded=False):
        st.markdown("Every tab reads this one file. Change an input here and every model downstream changes with it.")
        stages = [
            [("🗂 Company file", "your inputs", "#FFF2B3")],
            [("1–3 Unit economics", "contribution, CAC, retention", "#EEF1FA"), ("4–5 Market and adoption", "TAM · SAM · SOM, Bass curve", "#EEF1FA")],
            [("6 Three-year plan", "P&L, cash trough", "#EEF1FA"), ("7–8 Ask and term sheet", "dilution, ESOP, anti-dilution", "#EEF1FA")],
            [("9 Free cash flow", "TADKA", "#E8F5EC"), ("10 Discount rate", "dal and tadka", "#E8F5EC"), ("11 Valuation", "five methods, one range", "#E8F5EC")],
            [("12–13 Exits and risk", "expected multiple, Monte Carlo", "#FDE8D7"), ("14–21 The real world", "regulation, fraud, ethics, people", "#FDE8D7")],
            [("22 Decision · 23 Passport", "invest or not, and why", "#F8D7DA")],
        ]
        html = "<div style='display:flex; flex-direction:column; align-items:center; gap:4px;'>"
        for i, row in enumerate(stages):
            if i: html += "<div style='font-size:1.8rem; color:#5B6075; line-height:1;'>⬇</div>"
            html += "<div style='display:flex; gap:12px; flex-wrap:wrap; justify-content:center;'>"
            for t, sub, col in row:
                html += (f"<div style='background:{col}; border:1.5px solid #213F9A33; border-radius:12px; padding:10px 18px; min-width:220px; text-align:center;'>"
                         f"<div style='font-size:1.15rem; font-weight:700; color:#213F9A;'>{t}</div><div style='font-size:0.98rem; color:#333;'>{sub}</div></div>")
            html += "</div>"
        st.markdown(html + "</div>", unsafe_allow_html=True)
        st.table(pd.DataFrame(MODEL_MAP, columns=["Model", "Takes these inputs", "Gives you", "Tab"]).set_index("Model"))
        sticky("Read it top to bottom: <b>facts</b> (what the business earns and costs) → <b>market</b> (how big it can get) → "
               "<b>money</b> (how much cash it needs and what that costs the founders) → <b>value</b> (five ways to price it) → "
               "<b>judgement</b> (what could go wrong, and would you sign).", "blue", big=True)

    with st.expander("📖 What every input means (parameter guide)", expanded=False):
        sec = st.selectbox("Section", [s_ for s_, _ in FIELDS] + ["Monte Carlo ranges"], key="pg_sec")
        if sec == "Monte Carlo ranges":
            st.markdown("The **Risk** tab (13) draws 10,000 random futures. For each it picks a year-3 metric and an exit multiple from a "
                        "triangle shaped by your **lowest**, **most likely** and **highest** guesses, then values the company with the VC method. "
                        "Wider ranges mean more honest uncertainty, not a worse company.")
        else:
            rows_ = [(lab, PARAM.get(k, ("", "", ""))[0], PARAM.get(k, ("", "", ""))[1], PARAM.get(k, ("", "", ""))[2], fmt_in(CO.get(k)))
                     for s_, flds in FIELDS if s_ == sec for k, lab, _ in flds]
            st.table(pd.DataFrame(rows_, columns=["Input", "What it means", "Used in tabs", "Sensible range or check", "Now"]).set_index("Input"))
        st.caption("Tip: hover over the ⓘ next to any input in the form below for the same explanation.")

    chk = file_checks(CO)
    if chk:
        st.markdown("**🔎 Sanity check on the current inputs**")
        for lvl, m in chk: note(m, lvl)
    else:
        note("🔎 Sanity check: no inconsistencies found in the current inputs.", "ok")

    with st.form("file"):
        new = {}
        for sec, flds in FIELDS:
            st.markdown(f"**{sec}**")
            cols = st.columns(3)
            for i, (k, lab, typ) in enumerate(flds):
                h = PARAM.get(k); hp = f"{h[0]}  \nUsed in tabs: {h[1]}.  \nCheck: {h[2]}" if h else None
                with cols[i % 3]:
                    v = CO.get(k)
                    if typ == "txt": new[k] = st.text_input(lab, value=str(v or ""), key=f"f_{k}", help=hp)
                    elif typ == "int": new[k] = int(st.number_input(lab, value=int(v or 0), step=1, key=f"f_{k}", help=hp))
                    else: new[k] = float(st.number_input(lab, value=float(v or 0.0), format="%.4f", key=f"f_{k}", help=hp))
        st.markdown("**Monte Carlo ranges** (year-3 metric in ₹ cr; exit multiple in ×)")
        mc = list(CO["mc"]); cc = st.columns(6); labs = ["Metric: lowest", "Metric: most likely", "Metric: highest", "Multiple: lowest", "Multiple: most likely", "Multiple: highest"]
        for i in range(6): mc[i] = cc[i].number_input(labs[i], value=float(mc[i]), key=f"f_mc{i}", help="Tab 13 draws year-3 values and multiples from a triangle with these three points.")
        if st.form_submit_button("💾 Save the company file", type="primary"):
            CO.update(new); CO["mc"] = tuple(mc); st.success("Saved. Every tab now uses these inputs."); st.rerun()
    nextstep("**1 · Business model**.")


def fmt_in(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return f"{v:,.4g}" if abs(v) < 1e6 else f"{v:,.0f}"
    return str(v or "")


# ------------------------------------------------------------------ 1 · business model
def p_unit(d):
    st.header("1 · Business model and unit economics")
    howto("find out who pays, what one unit earns, and how many units you need to stop losing money.",
          "if one unit loses money, growth makes things worse, whatever the valuation says.",
          "contribution per unit, break-even units, and (for subscription models) LTV ÷ CAC.")
    concept_notes([C["unit"], C["burn"]])
    st.markdown(f"**{st.session_state.name}** · {CO['model']} · *{CO['tagline']}*")
    if is_lender():
        note("A lender's 'unit' is ₹100 lent. See **Valuation → Lender P/B** for return on assets and equity. Here we look at the deal and the capital it needs.", "ok")
        st.metric("Equity needed to grow the loan book", cr(d["ask"]), help="(target book − book today) ÷ (1 + debt ÷ equity)")
        record("ask", "2 · Is the ask sensible?", "The ask (₹ cr)", d["ask"])
    else:
        c = st.columns(4)
        c[0].metric("Contribution a month", lakh(d["contrib"]), help="Revenue − variable costs")
        c[1].metric("Burn a month", lakh(d["burn"]), help="Fixed costs − contribution")
        c[2].metric(f"Contribution per {CO['unit']} a month", f"₹{d['cpu']:,.1f}")
        c[3].metric("Break-even units ÷ today", f"{d['gap']:.1f}×", help="(Fixed costs ÷ contribution per unit) ÷ units today")
        predict("gap", f"How many times today's volume does {st.session_state.name} need to break even?", "×", d["gap"], "x")
        f = fig_base(320)
        f.add_bar(x=["Today", "Break-even"], y=[CO["units"], d["be"]], marker_color=[GREY, NAVY], text=[inr_int(CO["units"]), inr_int(d["be"])], textposition="outside")
        f.update_layout(title=f"{CO['unit'].capitalize()}s: today vs break-even", yaxis_title="Units")
        st.plotly_chart(f, width="stretch")
        record("cpu", "2 · Is the ask sensible?", f"Contribution per {CO['unit']} a month (₹)", d["cpu"], "rs")
        record("gap", "2 · Is the ask sensible?", "Break-even units ÷ today", d["gap"], "x")
        source_box("cpu")
    if CO.get("fee"):
        st.subheader("Lifetime value vs acquisition cost")
        c = st.columns(3)
        c[0].metric("LTV per customer", f"₹{d['ltv']:,.0f}", help="Yearly contribution ÷ churn")
        c[1].metric("LTV ÷ CAC", f"{d['ltvcac']:.2f}", delta="below 3: weak" if d["ltvcac"] < 3 else "healthy", delta_color="inverse" if d["ltvcac"] < 3 else "normal")
        c[2].metric("CAC payback", f"{d['payback']:.0f} months")
        record("ltvcac", "2 · Is the ask sensible?", "LTV ÷ CAC", d["ltvcac"], "x")
    disconfirm("What contribution per unit would make the business break even at today's volume? Is any pricing or cost change realistic?")
    st.text_area("Your judgement: is the unit healthy, and what single change would fix it?", key="j_unit", height=80)
    nextstep("**2 · Go-to-market**: what does it cost to win a customer?")


# ------------------------------------------------------------------ 2 · market
def p_market(d):
    st.header("4 · Market size: TAM, SAM and SOM")
    howto("size the market three ways, from everyone who could pay down to what you can win.",
          "investors trust a small, evidenced SOM more than a huge TAM.",
          "TAM, SAM and SOM in ₹ crore, and where each filter comes from.")
    concept_notes([C["tam"]])
    sticky("🔵 The customer counts and shares here are **illustrative starting values**. Replace them with your own evidence in the sliders, and say where each comes from.", "blue")
    c1, c2 = st.columns([1, 1.2])
    with c1:
        CO["tam_customers"] = st.number_input(f"All possible customers ({CO['customers_label']})", value=float(CO["tam_customers"]), step=1e6, format="%.0f")
        CO["tam_arpu"] = st.number_input("Revenue per customer per year at maturity (₹)", value=float(CO["tam_arpu"]), step=50.0)
        CO["sam_share"] = st.slider("Share you can serve with your product, channels and licence (SAM ÷ TAM)", 0.01, 1.0, float(CO["sam_share"]), 0.01)
        CO["som_share"] = st.slider("Share of SAM you can realistically win in 3 years (SOM ÷ SAM)", 0.001, 0.30, float(CO["som_share"]), 0.001, format="%.3f")
        d = compute(CO)
    with c2:
        f = go.Figure(go.Funnel(y=["TAM", "SAM", "SOM"], x=[d["tam"], d["sam"], d["som"]], texttemplate="₹%{x:,.0f} cr", marker_color=[NAVY, TEAL, ORG]))
        f.update_layout(height=330, margin=dict(l=10, r=10, t=10, b=10), font=dict(size=16)); st.plotly_chart(f, width="stretch")
    c = st.columns(3)
    c[0].metric("TAM", cr(d["tam"], 0)); c[1].metric("SAM", cr(d["sam"], 0)); c[2].metric("SOM (3 years)", cr(d["som"], 1))
    note(f"**Cross-check:** the founders project year-3 revenue of **{cr(CO['y3_rev'], 1)}**. That is **{CO['y3_rev'] / d['sam'] * 100:.1f}% of SAM** and "
         f"**{CO['y3_rev'] / d['som'] * 100 if d['som'] else 0:.0f}% of your SOM**. Above 100% of SOM means the plan needs more market than you think you can win.")
    record("tam", "1 · Facts", "TAM (₹ cr)", d["tam"]); record("sam", "1 · Facts", "SAM (₹ cr)", d["sam"]); record("som", "1 · Facts", "SOM in 3 years (₹ cr)", d["som"])
    source_box("som", "Where do your SAM and SOM shares come from?")
    with st.expander("🧮 Bottom-up check (how investors test SOM)"):
        a, b, cc = st.columns(3)
        reps = a.number_input("Sales people (or partner branches)", value=20, step=1)
        per = b.number_input("Customers each signs a month", value=150, step=10)
        months = cc.number_input("Months", value=36, step=6)
        bu = reps * per * months * CO["arpu_now"] / 1e7
        st.write(f"Bottom-up customers in {months} months: **{inr_int(reps * per * months)}**, worth about **{cr(bu, 1)} a year** at today's revenue per customer (₹{CO['arpu_now']:,.0f}).")
    disconfirm("Which single filter between TAM and SOM are you least sure of, and what data would settle it?")
    st.text_area("Your judgement: is the founders' year-3 revenue inside a believable SOM?", key="j_market", height=80)
    nextstep("**5 · Adoption** turns SAM into a year-by-year customer curve.")


# ------------------------------------------------------------------ 3 · Bass
def p_bass_startup(d):
    howto("model how fast the whole category adopts (an S-curve), and how many of those new adopters you win.",
          "the founders' year-3 revenue hides an adoption speed. This tab makes it visible and testable.",
          "year-3 customers and revenue from the model, and the speed (q) or share the founders' plan needs.")
    concept_notes([C["bass"]])
    c1, c2 = st.columns([1, 1.5])
    with c1:
        CO["bass_p"] = st.slider("p: innovators (adopt on their own)", 0.001, 0.10, float(CO["bass_p"]), 0.001, format="%.3f")
        CO["bass_q"] = st.slider("q: imitators (adopt because others have)", 0.05, 1.50, float(CO["bass_q"]), 0.01)
        CO["bass_m_share"] = st.slider("Share of SAM that will ever adopt", 0.05, 1.0, float(CO["bass_m_share"]), 0.05)
        CO["pen_now"] = st.slider("Share of those already adopted today", 0.0, 0.9, float(CO["pen_now"]), 0.01)
        CO["win"] = st.slider(f"{st.session_state.name}'s share of NEW adopters", 0.005, 0.30, float(CO["win"]), 0.005, format="%.3f")
        CO["arpu_growth"] = st.slider("Yearly growth in revenue per customer", 0.0, 0.30, float(CO["arpu_growth"]), 0.01)
        sticky("🔵 Commonly cited average values are about **p = 0.03** and **q = 0.38**. Anything far above needs evidence.", "blue")
        sticky("🇮🇳 Real evidence: on NPCI monthly data, UPI's imitation is about **3,000×** its innovation (Shalini & Sabitha, 2024). See sub-tab ② to fit it yourself, or try [The Imitation Engine](https://lifinlab.com/labs/fintech/bass-diffusion/).", "grn")
    b = bass_path(CO)
    with c2:
        f = fig_base(330)
        f.add_scatter(x=b["t"], y=b["Ncat"] / 1e5, name="Whole category (lakh adopters)", line=dict(color=GREY, width=3))
        f.add_bar(x=b["t"], y=b["new"] / 1e5, name="New adopters each year (lakh)", marker_color="#C9CEDD")
        f.update_layout(title="The S-curve: the whole category", xaxis_title="Years from today", yaxis_title="Lakh")
        st.plotly_chart(f, width="stretch")
        f2 = fig_base(300)
        f2.add_scatter(x=b["t"][:6], y=b["rev"][:6], name="Revenue from the model", line=dict(color=NAVY, width=4))
        f2.add_scatter(x=[3], y=[CO["y3_rev"]], mode="markers+text", name="Founders' year 3", marker=dict(color=RED, size=16), text=[cr(CO["y3_rev"], 1)], textposition="top center")
        f2.update_layout(title=f"{st.session_state.name}: revenue (₹ cr)", xaxis_title="Years from today", yaxis_title="₹ crore")
        st.plotly_chart(f2, width="stretch")
    qn = q_needed(CO); wn = win_needed(CO)
    c = st.columns(3)
    c[0].metric("Year-3 customers (model)", inr_int(b["cust"][3]))
    c[1].metric("Year-3 revenue (model)", cr(b["rev"][3], 1), delta=f"{(b['rev'][3] / CO['y3_rev'] - 1) * 100:+.0f}% vs founders")
    c[2].metric("Peak adoption year (category)", f"{max(math.log(CO['bass_q'] / CO['bass_p']) / (CO['bass_p'] + CO['bass_q']) - b['t0'], 0):.1f} years")
    predict("q", "What imitation rate q would the founders' year-3 revenue need (other inputs fixed)?", "q", qn if qn else 3.0, "num", tol=0.3)
    msg = (f"To reach the founders' year 3, the category would need **q ≈ {qn:.2f}** (you assumed {CO['bass_q']:.2f}), "
           if qn else "Even very fast imitation doesn't reach the founders' year 3; ")
    msg += f"or {st.session_state.name} would need to win **{wn * 100:.1f}%** of new adopters (you assumed {CO['win'] * 100:.1f}%)." if wn == wn else ""
    note(msg)
    if is_lender():
        sticky("🏦 For a lender, demand is rarely the limit: **equity is**. Every ₹4 of new loans needs ₹1 of equity at 3× leverage. Check the ask in tab 7.", "org")
    record("bass_rev3", "1 · Facts", "Year-3 revenue from the adoption model (₹ cr)", b["rev"][3]); record("q_need", "1 · Facts", "Imitation rate q the founders' plan needs", qn if qn else float("nan"), "num")
    source_box("bass_rev3", "Where do your p, q and share come from?")
    disconfirm("What would slow adoption: a competitor, a rule, a trust problem? Move one slider to show it.")
    st.text_area("Your judgement: is the founders' growth believable? Which slider did you have to push hardest?", key="j_bass", height=80)
    nextstep("**6 · Three-year plan**: what the plan costs in marketing and cash.")


# ------------------------------------------------------------------ 5b · Bass on real NPCI data (Shalini & Sabitha, 2024)
NPCI = json.loads(r"""{"UPI":{"start":"2016-07","vol":[0.09,0.09,0.09,0.1,0.29,1.99,4.46,4.38,6.37,7.2,9.36,10.35,11.63,16.8,30.98,76.96,105.02,145.64,151.83,171.4,178.05,190.08,189.48,246.37,273.75,312.02,405.87,482.36,524.94,620.17,672.75,674.19,799.54,781.79,733.54,754.54,822.29,918.35,955.02,1148.36,1218.77,1308.4,1305.02,1325.69,1246.84,999.57,1234.5,1336.93,1497.36,1618.83,1800.14,2071.62,2210.23,2234.16,2302.73,2292.9,2731.68,2641.06,2539.57,2807.51,3247.82,3555.55,3654.3,4218.65,4186.48,4566.3,4617.15,4527.49,5405.65,5583.05,5955.2,5862.75,6288.4,6579.63,6780.8,7305.42]},"IMPS":{"start":"2013-09","vol":[1.02,1.22,1.31,1.84,2.03,2.23,3,3.11,3.3,3.71,4.26,4.8,5.86,6.51,7.09,8.38,9.33,10.08,12.02,12.37,13.32,13.82,15.6,16.65,17.72,19.42,19.08,20.52,22.48,23.8,25.98,26.78,27.66,29.68,32.18,33.89,35.93,42.11,36.17,52.86,62.43,59.75,67.41,65.08,66.72,65.84,69.07,75.66,82.85,88.12,89.49,98.01,99.59,99.25,110.16,109.55,116.62,120.49,127.38,133.58,135.74,154.62,149.94,176.93,171.51,166.37,190.18,185.04,183.33,171.33,189.28,200.31,204.16,236.93,228.08,256.47,259.53,247.8,216.82,122.47,166.68,198.91,222.1,246.12,279.61,318.97,339.11,355.69,346.55,318.79,363.14,322.96,279.81,303.76,349.76,379.71,384.88,430.67,412.05,442.98,440.17,420.93,492,471.62,484.81,455.7,460.83,466.91,462.69]},"FASTag (NETC)":{"start":"2016-12","vol":[3.19,6.41,6.55,7.5,7.41,8.07,8.21,8.64,9.66,10.14,9.79,10.7,12.29,12.93,13.71,15.49,15.88,17.87,18.29,18.47,20.39,20.64,22.28,21.22,24.21,24.52,23.85,26.73,25.98,27.52,26.61,27.26,27.78,29.01,31.46,34.92,64.33,93.02,110.13,84.55,10.26,55.17,81.92,86.62,96.83,110.08,122.36,124.88,138.41,148.56,158.96,193.21,164.32,116.48,157.86,192.33,201.2,193.61,214.23,214.13,242.07,231.01,243.64,270.41,265.98,285.37,277.94,265.14,271.96,259.15]},"BHIM":{"start":"2016-12","vol":[0.04,1.72,1.97,2.46,3.19,3.98,4.62,5.43,6.81,7.6,7.63,8.19,9.07,9.57,9.88,11.95,12.6,14.16,16.34,16.42,16.5,16.33,18.27,17.35,17.06,13.98,12.83,14.92,15.15,15.77,15.49,16.01,16.89,17.18,16.96,15.76,17.82,18.54,18.4,17.05,13.9,16.8,17.87,19.77,20.36,21.33,24.44,23.47,24.71,23.28,20.36,24.32,22.16,20.92,22.74,23.65,26.21,25.25,27.16,25.13,27.01,25.74,23.18,24.79,25.6,26.47,22.5,24.32,24.83,25.02]},"*99# (USSD)":{"start":"2016-12","vol":[0.03,0.31,0.22,0.21,0.19,0.19,0.2,0.19,0.19,0.2,0.18,0.18,0.18,0.17,0.16,0.17,0.14,0.14,0.14,0.14,0.13,0.13,0.11,0.12,0.12,0.11,0.11,0.1,0.1,0.1,0.09,0.08,0.08,0.09,0.12,0.07,0.08,0.08,0.07,0.07,0.07,0.07,0.08,0.09,0.09,0.09,0.1,0.09,0.09,0.09,0.08,0.09,0.1,0.1,0.1,0.11,0.11,0.11,0.11,0.1,0.11,0.08,0.07,0.07,0.09,0.1,0.1,0.16,0.16,0.15]}}""")
PAPER_SRC = "Shalini & Sabitha (2024), <i>Fintech Innovation Adoption in Digital Payment Landscape during the Pandemic: An Empirical Evidence</i>, IIM Kozhikode Society & Management Review 14(2). Data: NPCI monthly volumes (million transactions)."
IMITATION_URL = "https://lifinlab.com/labs/fintech/bass-diffusion/"
# Table 2 of the paper: monthly p, q and market potential M (million transactions), with the first month of each fitting window.
PAPER_T2 = {"UPI": dict(p=1.9637001861977066e-05, q=0.06031104598237997, M=1e7, start="2016-07"),
            "IMPS": dict(p=1.3194655556035522e-06, q=0.04752787776366652, M=1e7, start="2013-09"),
            "FASTag (NETC)": dict(p=7.404072045843443e-07, q=0.019581620894930762, M=1e8, start="2020-07"),
            "BHIM": dict(p=8.116837245196568e-07, q=0.019581620893296587, M=1e7, start="2016-12"),
            "*99# (USSD)": dict(p=3.4214024300204877e-09, q=0.018307524349765632, M=1e7, start="2016-12")}
EVENTS = [("2016-11", "Demonetisation"), ("2019-12", "FASTag mandate on highways"), ("2020-03", "COVID-19 lockdown"), ("2021-02", "FASTag compulsory")]


def npci_series(name):
    d = NPCI[name]
    months = pd.period_range(d["start"], periods=len(d["vol"]), freq="M").strftime("%Y-%m").tolist()
    return pd.Series(d["vol"], index=months, dtype=float)


def bass_pred_recursive(v, p, q, M):
    """Discrete Bass (1969) form used in the paper's spreadsheet: n(t) = [p + q N(t-1)/M] [M - N(t-1)], N = actual cumulative."""
    N = np.concatenate([[0.0], np.cumsum(v)[:-1]])
    return (p + q * N / M) * (M - N)


def bass_pred_closed(n, p, q, M):
    """Closed form: n(t) = M [F(t) - F(t-1)], with F(0) = 0."""
    t = np.arange(0, n + 1, dtype=float)
    return M * np.diff(bass_F(t, p, q))


def bass_fit(v, M, form, p0, q0, fit_M=False):
    from scipy.optimize import least_squares
    def resid(x):
        p, q = 10 ** x[0], x[1]; MM = 10 ** x[2] if fit_M else M
        pr = bass_pred_recursive(v, p, q, MM) if form == "rec" else bass_pred_closed(len(v), p, q, MM)
        return pr - v
    x0 = [math.log10(max(p0, 1e-12)), q0] + ([math.log10(M)] if fit_M else [])
    lo = [-13, 0.0] + ([math.log10(max(v.sum() * 1.01, 1))] if fit_M else [])
    hi = [-0.5, 1.0] + ([12] if fit_M else [])
    x0 = [min(max(a, l + 1e-9), h - 1e-9) for a, l, h in zip(x0, lo, hi)]
    best = None
    for start in [x0, [x0[0] + 1] + x0[1:], [x0[0] - 1] + x0[1:]]:
        start = [min(max(a, l + 1e-9), h - 1e-9) for a, l, h in zip(start, lo, hi)]
        r = least_squares(resid, start, bounds=(lo, hi), x_scale="jac", max_nfev=4000)
        if best is None or r.cost < best.cost: best = r
    x = best.x
    return 10 ** x[0], x[1], (10 ** x[2] if fit_M else M)


def describe(s):
    return {"Mean": s.mean(), "Median": s.median(), "Standard deviation": s.std(), "Minimum": s.min(), "Maximum": s.max(),
            "Skewness": s.skew(), "Kurtosis": s.kurt(), "Sum": s.sum(), "Months (count)": len(s), "From": s.index[0], "To": s.index[-1]}


def p_bass_npci(d):
    st.subheader("Fit the Bass model to real Indian payments data")
    sticky(f"🔬 This sub-tab follows the method of **{PAPER_SRC}**", "blue")
    st.markdown(f"🌐 Want the same idea on yearly UPI data with shocks and policy? Open **[The Imitation Engine: Bass Diffusion Lab]({IMITATION_URL})** on LiFin Lab.")

    with st.expander("📐 The model, step by step (as in the paper)", expanded=True):
        st.markdown("**1 · The adoption hazard.** Among people who have not yet adopted, the share adopting now is innovation plus imitation × the share already adopted.")
        st.latex(r"\frac{f(t)}{1 - F(t)} = p + q\,F(t)")
        st.caption("p = coefficient of innovation (adopt on their own: ads, curiosity). q = coefficient of imitation (adopt because others have). F(t) = share of the market that has adopted by time t; f(t) = the rate at which they adopt.")
        st.markdown("**2 · Solve with F(0) = 0** to get the S-curve:")
        st.latex(r"F(t) = \frac{1 - e^{-(p+q)t}}{1 + \frac{q}{p}\,e^{-(p+q)t}}")
        st.markdown("**3 · Monthly data are discrete**, so predicted adoptions in month t are")
        st.latex(r"\hat N(t) = M \times \big[F(t) - F(t-1)\big]")
        st.caption("M = market potential: everything that will ever be adopted (here, in million transactions).")
        st.markdown("**4 · The spreadsheet (Bass 1969) version** uses last month's *actual* cumulative volume N(t−1):")
        st.latex(r"\hat n(t) = \Big[p + q\,\frac{N(t-1)}{M}\Big]\big[M - N(t-1)\big] = pM + (q - p)\,N(t-1) - \frac{q}{M}N(t-1)^2")
        st.markdown("**5 · Estimate by nonlinear least squares** (Srinivasan & Mason, 1986): choose p, q (and M) to make the squared misses as small as possible.")
        st.latex(r"\text{SSE} = \sum_{t=1}^{T}\big[N(t) - \hat N(t)\big]^2")
        st.markdown("**6 · Read the ratio q / p.** A large q/p means adoption is driven by imitation (word of mouth, network effects), not by innovators.")
        st.latex(r"\text{Peak month} \approx \frac{\ln(q/p)}{p + q}")

    c1, c2 = st.columns([1, 1.6])
    with c1:
        prod = st.selectbox("Payment product", list(NPCI), key="npci_prod")
        s_all = npci_series(prod); T2 = PAPER_T2[prod]
        months = s_all.index.tolist()
        default_start = T2["start"] if T2["start"] in months else months[0]
        if st.session_state.get("npci_prev") != prod:
            st.session_state.npci_start = default_start; st.session_state.npci_prev = prod
        start = st.select_slider("Fit from month (use this to test a structural break)", options=months[:-12], key="npci_start")
        mode = st.radio("Where do p and q come from?", ["Paper's estimates (Table 2)", "Re-estimate (least squares)", "Set by hand"], key="npci_mode")
        form = "rec"
        if mode != "Paper's estimates (Table 2)":
            form = "rec" if st.radio("Equation to fit", ["Spreadsheet form (step 4, as in the paper)", "Closed form (step 3)"], key="npci_form").startswith("Spreadsheet") else "closed"
        Mopts = [1e5, 1e6, 1e7, 1e8, 1e9]
        M = st.select_slider("Market potential M (million transactions)", options=Mopts, value=T2["M"], format_func=lambda x: f"{x:,.0f}", key=f"npci_M_{prod}")
        fitM = mode == "Re-estimate (least squares)" and st.checkbox("Also estimate M", key="npci_fitM")
    s = s_all[s_all.index >= start]; v = s.values

    if mode == "Paper's estimates (Table 2)":
        p, q = T2["p"], T2["q"]
    elif mode == "Re-estimate (least squares)":
        p, q, M = bass_fit(v, M, form, T2["p"], T2["q"], fitM)
    else:
        with c1:
            lp = st.slider("log10 p (innovation)", -10.0, -1.0, float(round(math.log10(T2["p"]), 1)), 0.1, key=f"npci_lp_{prod}")
            q = st.slider("q (imitation, per month)", 0.0, 0.30, float(round(T2["q"], 3)), 0.001, format="%.3f", key=f"npci_q_{prod}")
            p = 10 ** lp
    pred = bass_pred_recursive(v, p, q, M) if form == "rec" else bass_pred_closed(len(v), p, q, M)
    sse = float(((v - pred) ** 2).sum()); rmse = math.sqrt(sse / len(v))
    r2 = 1 - sse / float(((v - v.mean()) ** 2).sum()) if len(v) > 1 else float("nan")

    with c2:
        f = fig_base(380)
        f.add_scatter(x=s_all.index, y=s_all.values, name="Actual (NPCI)", mode="lines+markers", line=dict(color=NAVY, width=2), marker=dict(size=5))
        f.add_scatter(x=s.index, y=pred, name="Predicted (Bass)", line=dict(color=ORG, width=3, dash="dash"))
        for m_, lab in EVENTS:
            if months[0] <= m_ <= months[-1]:
                f.add_vline(x=m_, line=dict(color=GREY, dash="dot", width=1))
                f.add_annotation(x=m_, y=1, yref="paper", text=lab, showarrow=False, textangle=-90, xanchor="right", yanchor="top", font=dict(size=11, color=GREY))
        if start != months[0]:
            f.add_vrect(x0=months[0], x1=start, fillcolor="#E6E8EF", opacity=0.5, line_width=0)
        f.update_layout(title=f"{prod}: actual vs predicted monthly volume", xaxis_title="Month", yaxis_title="Million transactions",
                        legend=dict(orientation="h", y=-0.22, x=0, yanchor="top"), margin=dict(b=90))
        st.plotly_chart(f, width="stretch")
        f2 = fig_base(220)
        f2.add_bar(x=s.index, y=v - pred, marker_color=[GRN if e >= 0 else RED for e in v - pred], name="Actual − predicted")
        f2.update_layout(title="Misses (actual − predicted): long runs of one colour signal a break", yaxis_title="Million", showlegend=False)
        st.plotly_chart(f2, width="stretch")

    c = st.columns(6)
    c[0].metric("p (innovation)", f"{p:.2e}"); c[1].metric("q (imitation)", f"{q:.4f}")
    c[2].metric("q / p", f"{q / p:,.0f}" if p > 0 else "∞"); c[3].metric("M (million)", f"{M:.1e}".replace("e+0", "e").replace("e+", "e"))
    c[4].metric("SSE", f"{sse:,.1f}"); c[5].metric("Months fitted", f"{len(v)}")
    st.caption(f"RMSE {rmse:,.2f} million a month · R² {r2:.3f} · window {s.index[0]} to {s.index[-1]} · monthly parameters")
    if prod == "FASTag (NETC)":
        sticky("🚧 **Structural break.** Slide the start month back to Dec 2016 and re-estimate: the curve can't follow the jump after the 2019 mandate. Adoption was <i>forced</i>, not imitated, so the paper re-fits FASTag from July 2020.", "org")
    if prod == "*99# (USSD)":
        sticky("📵 A huge q/p with tiny volumes: imitation dominates, but there are few adopters to imitate. A large ratio is not the same as fast growth.", "pink")

    st.markdown("#### All five products, side by side")
    rows_ = []
    for k in NPCI:
        t = PAPER_T2[k]
        rows_.append({"Product": k, "p": f"{t['p']:.2e}", "q": f"{t['q']:.3f}", "q / p": f"{t['q'] / t['p']:,.0f}", "M (million)": f"{t['M']:,.0f}", "Fitted from": t["start"]})
    st.dataframe(pd.DataFrame(rows_), hide_index=True, width="stretch")
    st.caption("Monthly estimates from Table 2 of the paper. Which product is most imitation-driven, and does that match how fast it grew?")
    with st.expander("📊 Descriptive statistics (monthly volume, million transactions)"):
        ds = pd.DataFrame({k: describe(npci_series(k)) for k in NPCI})
        st.dataframe(ds.map(lambda x: f"{x:,.2f}" if isinstance(x, (float, int, np.floating)) and not isinstance(x, bool) else x), width="stretch")
        st.caption("Full series for each product. A large gap between mean and median, and positive skew, are what an S-curve's early years look like.")

    st.markdown("#### What should a manager do with p and q?")
    t_star = math.log(q / p) / (p + q) if p > 0 and q > p else float("nan")
    n_star = M * (p + q) ** 2 / (4 * q) if q > 0 else float("nan")
    F_star = 0.5 - p / (2 * q) if q > p else float("nan")
    used = float(s.sum()) / M
    peak_m = (pd.Period(s.index[0], "M") + int(round(t_star)) - 1).strftime("%b %Y") if t_star == t_star and t_star < 1200 else "beyond 100 years"
    k = st.columns(4)
    k[0].metric("Peak month (model)", peak_m, help="t* = ln(q/p) ÷ (p + q), counted from the first month fitted")
    k[1].metric("Peak monthly volume", f"{n_star:,.0f} mn" if n_star == n_star else "n/a", help="n* = M (p + q)² ÷ 4q")
    k[2].metric("Share adopted at the peak", f"{F_star * 100:.1f}%" if F_star == F_star else "n/a", help="F* = ½ − p ÷ 2q")
    k[3].metric("Share of M used so far", f"{used * 100:.3f}%")
    st.latex(r"t^* = \frac{\ln(q/p)}{p+q} \qquad n^* = \frac{M(p+q)^2}{4q} \qquad F^* = \frac{1}{2} - \frac{p}{2q}")
    months_left = (t_star - len(v)) if t_star == t_star else float("nan")
    ratio = q / p if p > 0 else float("inf")
    if ratio >= 100:
        strat = f"**Pull, not push (q ÷ p ≈ {ratio:,.0f}).** Growth comes from users pulling in users. Spend on seeding the network (cashback, free merchant QR codes, interoperability) and on making use visible; adverts alone add little."
    elif ratio >= 5:
        strat = f"**Mixed (q ÷ p ≈ {ratio:,.0f}).** Launch marketing matters, but referrals soon take over. Front-load awareness, then shift budget to referral and community."
    else:
        strat = f"**Push (q ÷ p ≈ {ratio:,.1f}).** Word of mouth is weak. Growth lasts only as long as marketing spend does; check whether the product is useful enough to be recommended."
    if months_left == months_left:
        phase = (f"**Before the peak (about {months_left / 12:.1f} years after the last month of data).** Keep spending on acquisition: every new user recruits more. Build capacity for about {n_star:,.0f} million a month." if months_left > 0 else
                 f"**Past the peak (about {-months_left / 12:.1f} years before the last month of data).** New adoptions are slowing. Move budget from acquisition to retention, cross-selling and revenue (fees, credit, new features), and plan the next S-curve.")
    else:
        phase = "**No interior peak** (q ≤ p): adoption is fastest at launch and slows from then on."
    sticky("🎯 " + strat, "grn")
    sticky("⏱ " + phase, "yel")
    if used < 0.05:
        sticky(f"⚠️ Only {used * 100:.3f}% of M has been used, so the peak date and size depend almost entirely on the M you chose. Stress-test M before sizing capacity or valuing the business.", "pink")
    st.dataframe(pd.DataFrame([
        ["p (innovation)", "How many adopt on their own?", "Launch and awareness budget, early-adopter targeting"],
        ["q (imitation)", "How strongly do users pull in users?", "Referrals, network effects, visible use (QR at the counter)"],
        ["q ÷ p", "Push or pull?", "Seed the network and subsidise early users, or keep paying for marketing"],
        ["M (market potential)", "How big can this ever get?", "Total investment, capacity ceiling, valuation ceiling, when to diversify"],
        ["t* (peak timing)", "When is growth fastest?", "Scale servers, hiring and support; time fund-raising before it"],
        ["n* (peak volume)", "How busy is the busiest month?", "Size infrastructure and stress tests"],
        ["F* (share in at peak)", "When does growth start slowing?", "Switch from acquisition to retention and monetisation"],
    ], columns=["Result", "Question it answers", "Decision it drives"]), hide_index=True, width="stretch")
    st.caption("Policy lens: FASTag shows a mandate can replace imitation (forced adoption breaks the curve); *99# shows a high q ÷ p cannot help when the base of users is tiny.")
    st.text_area("Your decision: as this product's manager today, where would you put the next ₹100 crore, and why?", key="j_npci_mgr", height=80)

    st.markdown("#### Use this product as an analogue for your startup")
    st.markdown("The paper suggests using a similar product's p and q as **analogues** when a new product has no history, then updating them once data arrive. Bass rates scale with the period length, so a monthly rate × 12 ≈ a yearly rate.")
    pa, qa = p * 12, q * 12
    a = st.columns(3)
    a[0].metric("Yearly p (≈ monthly × 12)", f"{pa:.4f}"); a[1].metric("Yearly q (≈ monthly × 12)", f"{qa:.2f}"); a[2].metric("Average benchmark", "p 0.03 · q 0.38")
    if st.button(f"Use {prod}'s q for {st.session_state.name} in sub-tab 1", key="npci_use"):
        CO["bass_q"] = float(min(max(qa, 0.05), 1.5)); CO["bass_p"] = float(min(max(pa, 0.001), 0.10))
        st.session_state.npci_msg = f"Set q = {CO['bass_q']:.2f} and p = {CO['bass_p']:.3f} from {prod} (p is floored at 0.001, the slider's minimum). Open **① Your startup's curve** to see the effect."
        st.rerun()
    if st.session_state.get("npci_msg"):
        st.success(st.session_state.pop("npci_msg"))
    record("npci_qp", "1 · Facts", f"q/p for the analogue product ({prod})", q / p if p > 0 else float("nan"), "num")
    disconfirm("Is your startup really like this product? UPI had a government push, zero MDR and a ready bank base. Name one way your product differs.")
    st.text_area("Your reading: what drove adoption of this product, and what does the fit miss?", key="j_npci", height=80)


def p_bass(d):
    st.header("5 · Adoption: the Bass diffusion model")
    t1, t2 = st.tabs(["① Your startup's curve", "② Fit real data: NPCI (Shalini & Sabitha, 2024)"])
    with t1:
        p_bass_startup(d)
    with t2:
        p_bass_npci(d)


# ------------------------------------------------------------------ 4 · ask and dilution
def p_ask(d):
    st.header("7 · Runway, the ask and dilution")
    howto("work out how long the cash lasts, how much to raise, and what the founders give away now and later.",
          "the ask sets survival time; the price sets control for years.",
          "runway, the ask, the investor's share, and founders' stake after two more rounds.")
    concept_notes([C["burn"], C["dilution"], C["term"]])
    c = st.columns(4)
    if is_lender():
        c[0].metric("Equity ask", cr(d["ask"]), help="(target book − book) ÷ (1 + D/E)")
        c[1].metric("Runway", "Profitable")
    else:
        c[0].metric("Runway today", f"{d['runway']:.1f} months"); c[1].metric("The ask", cr(d["ask"]), help="Burn × 18 × 1.2 − cash")
    c[2].metric("Investor's share", pct(d["share"]), help="Ask ÷ (pre-money + ask)"); c[3].metric("Founders after two more 20% rounds", pct(d["f3"]))
    predict("share", f"What share of {st.session_state.name} does the investor get for the ask?", "%, as a decimal e.g. 0.2", d["share"], "pct", tol=0.1)
    st.subheader("Try a different price")
    a, b2 = st.columns(2)
    pre2 = a.slider("Pre-money you would accept (₹ cr)", 1.0, float(max(CO["pre"] * 2, 10)), float(CO["pre"]), 0.5)
    d2 = d["ask"] / (pre2 + d["ask"])
    rounds = b2.slider("Dilution in each later round", 0.10, 0.35, 0.20, 0.01)
    fnow = 1 - d2; stakes = [1.0, fnow, fnow * (1 - rounds), fnow * (1 - rounds) ** 2]
    f = fig_base(300)
    f.add_bar(x=["Before", "After this round", "After round 2", "After round 3"], y=[s * 100 for s in stakes], marker_color=NAVY, name="Founders", text=[f"{s * 100:.1f}%" for s in stakes], textposition="inside")
    f.add_bar(x=["Before", "After this round", "After round 2", "After round 3"], y=[(1 - s) * 100 for s in stakes], marker_color="#C9CEDD", name="Investors")
    f.update_layout(barmode="stack", yaxis_title="% of the company", title="Founders' share, round by round"); st.plotly_chart(f, width="stretch")
    if stakes[3] < 0.5:
        note(f"At ₹{pre2:.1f} cr pre-money, the founders fall to **{stakes[3] * 100:.1f}%** by round 3: below half. Many investors worry when founders own too little to stay motivated.", "warn")
    with st.expander("📄 Term sheet: who gets paid first if the exit is small? (liquidation preference)"):
        ex = st.slider("Exit value (₹ cr)", 1.0, float(max(d["post"] * 3, 20)), float(d["post"]), 0.5)
        inv = max(d["ask"], d["share"] * ex) if ex >= d["ask"] else ex
        st.write(f"With a 1× non-participating preference, the investor takes **{cr(min(inv, ex))}** and the founders **{cr(max(ex - min(inv, ex), 0))}** "
                 f"(founders own {pct(d['fnow'])}, but are paid after the investor's ₹{d['ask']:.2f} cr comes back).")
    record("runway", "1 · Facts", "Runway today (months)", d["runway"] if not is_lender() else float("nan"), "mo")
    record("ask", "1 · Facts", "The ask (₹ cr)", d["ask"]); record("share", "1 · Facts", "Investor's share", d["share"], "pct")
    record("f3", "2 · Is the ask sensible?", "Founders after two more 20% rounds", d["f3"], "pct")
    record("runway2", "2 · Is the ask sensible?", "Runway after the ask (months)", d["runway2"] if not is_lender() else float("nan"), "mo")
    source_box("ask")
    disconfirm("If the next round is six months late, does the ask still get you there? What would you cut first?")
    st.text_area("Your judgement: is the ask the right size, and is the price fair to both sides?", key="j_ask", height=80)
    nextstep("**8 · Term sheet**: the fine print behind the share.")

# ------------------------------------------------------------------ 5 · TADKA
def p_tadka(d):
    st.header("9 · Forecast and free cash flow (TADKA)")
    howto("turn the revenue forecast into the cash investors could actually take out, step by step.",
          "a DCF values cash, not profit or EBITDA.",
          "year-3 free cash flow and how much of the operating profit survives the TADKA steps.")
    concept_notes([C["tadka"]])
    src = st.radio("Revenue path to use", ["Founders' projection (today → year 3)", "Adoption model (tab 5)"], horizontal=True, key="rev_src")
    if src.startswith("Adoption") and not is_lender():
        b = bass_path(CO); CO["y3"] = float(b["rev"][3]); d = compute(CO)
        note(f"Using the adoption model: year-3 revenue **{cr(CO['y3'], 1)}**. Every later tab now uses this figure (switch back to restore the founders' {cr(CO['y3_rev'], 1)}).", "ok")
    elif not is_lender() and CO["y3"] != CO["y3_rev"]:
        CO["y3"] = CO["y3_rev"]; d = compute(CO)
    if not is_lender():
        c = st.columns(4)
        CO["ebit"] = c[0].slider("EBIT margin", 0.0, 0.6, float(CO["ebit"]), 0.01)
        CO["dep"] = c[1].slider("Depreciation (% of revenue)", 0.0, 0.10, float(CO["dep"]), 0.0025, format="%.4f")
        CO["capex"] = c[2].slider("Capex (% of revenue)", 0.0, 0.15, float(CO["capex"]), 0.0025, format="%.4f")
        CO["nwc"] = c[3].slider("Increase in working capital (% of revenue)", 0.0, 0.10, float(CO["nwc"]), 0.0025, format="%.4f")
    else:
        CO["book_inc"] = st.slider("Yearly increase in the loan book (₹ cr)", 0.0, 30.0, float(CO["book_inc"]), 0.5)
    d = compute(CO); T = d["tadka"]
    rows = [["Revenue" if not is_lender() else "Profit after tax"] + list(T["rev"]),
            ["EBIT"] + list(T["ebit"]), ["T: × (1 − 25% tax)" if not is_lender() else "T: profit is already taxed"] + list(T["T"]),
            ["A: + depreciation"] + list(T["A"]), ["D: − capex"] + list(T["D"]),
            ["K: − working capital" if not is_lender() else "K: − equity kept to grow the book"] + list(T["K"]), ["A: free cash flow"] + list(T["fcf"])]
    df = pd.DataFrame(rows, columns=["₹ crore", "Year 1", "Year 2", "Year 3"])
    st.dataframe(df.style.format({"Year 1": "{:.2f}", "Year 2": "{:.2f}", "Year 3": "{:.2f}"}), hide_index=True, width="stretch")
    i = 2; start = T["ebit"][i] if not is_lender() else T["rev"][i]
    f = go.Figure(go.Waterfall(x=["EBIT" if not is_lender() else "Profit", "T", "A", "D", "K", "FCF"],
                               measure=["absolute", "relative", "relative", "relative", "relative", "total"],
                               y=[start, T["T"][i] - start, T["A"][i], T["D"][i], T["K"][i], 0],
                               text=[f"{v:.2f}" for v in [start, T["T"][i] - start, T["A"][i], T["D"][i], T["K"][i], T["fcf"][i]]],
                               connector=dict(line=dict(color=GREY)), increasing=dict(marker_color=TEAL), decreasing=dict(marker_color=RED), totals=dict(marker_color=GRN)))
    f.update_layout(height=330, title="Year 3: from operating profit to free cash flow (₹ cr)", margin=dict(t=40, b=10, l=10, r=10), font=dict(size=15))
    st.plotly_chart(f, width="stretch")
    predict("fcf3", "What is year-3 free cash flow?", "₹ cr", T["fcf"][2], "cr")
    record("fcf3", "3 · What is it worth?", "Year-3 free cash flow (₹ cr)", T["fcf"][2])
    if is_lender():
        note("For a lender, growth itself uses cash: each ₹4 of new loans needs ₹1 of equity. That's why its free cash flow is far below its profit.", "warn")
    source_box("fcf3", "Where do your margins come from?")
    disconfirm("Which TADKA line would an auditor question first? What happens to FCF if it doubles?")
    st.text_area("Your judgement: how much of the operating profit is real cash, and why?", key="j_tadka", height=80)
    nextstep("**10 · Discount rate**.")


# ------------------------------------------------------------------ 6 · discount rate
def p_rate(d):
    st.header("10 · The discount rate: dal and tadka")
    howto("find a cost of equity from a listed peer, then decide the extra premium a startup investor needs.",
          "the discount rate decides the DCF; a 10-point change can halve the value.",
          "the asset beta, CAPM cost of equity and your startup premium.")
    concept_notes([C["dal"]])
    c = st.columns(4)
    CO["peer_b"] = c[0].number_input(f"Peer's equity beta ({CO['peer_name']})", value=float(CO["peer_b"]), step=0.05)
    CO["peer_de"] = c[1].number_input("Peer's debt ÷ equity", value=float(CO["peer_de"]), step=0.1)
    CO["own_de"] = c[2].number_input(f"{st.session_state.name}'s own debt ÷ equity", value=float(CO["own_de"]), step=0.1)
    CO["rate"] = c[3].slider("Discount rate you will use", 0.10, 0.60, float(CO["rate"]), 0.01)
    d = compute(CO)
    sticky("🔵 Peer betas, the 7% risk-free rate and the 7% market premium are **illustrative teaching inputs**. Check current data before using them in a real pitch.", "blue")
    f = fig_base(300)
    f.add_bar(x=["Peer (with its debt)", "Dal: asset beta", f"{st.session_state.name} (own debt)"], y=[CO["peer_b"], d["ba"], d["be2"]],
              marker_color=[GREY, "#E9B949", NAVY], text=[f"{CO['peer_b']:.2f}", f"{d['ba']:.2f}", f"{d['be2']:.2f}"], textposition="outside")
    f.update_layout(title="Scrape off the peer's tadka, then add your own", yaxis_title="Beta"); st.plotly_chart(f, width="stretch")
    c = st.columns(4)
    c[0].metric("Asset beta (dal)", f"{d['ba']:.2f}"); c[1].metric("Equity beta (your bowl)", f"{d['be2']:.2f}")
    c[2].metric("CAPM cost of equity", pct(d["ke"])); c[3].metric("Startup premium you're adding", pct(d["prem"]))
    predict("ke", "What is the CAPM cost of equity (7% + beta × 7%)?", "decimal, e.g. 0.15", d["ke"], "pct", tol=0.1)
    record("ke", "3 · What is it worth?", "CAPM cost of equity", d["ke"], "pct"); record("rate", "3 · What is it worth?", "Discount rate used", CO["rate"], "pct")
    source_box("rate", "Why this premium over CAPM?")
    disconfirm("Should the risk of failure go in the discount rate, or in the cash flows as a probability? What changes if you move it?")
    st.text_area("Your judgement: what rate would you defend to an investor, and why?", key="j_rate", height=80)
    nextstep("**11 · Valuation**.")


# ------------------------------------------------------------------ 7 · valuation
def p_val(d):
    st.header("11 · Valuation: five methods, one company")
    howto("value the startup with every method that fits, and see where the ask sits.",
          "no single method is the answer; investors triangulate.",
          "a value or range from each method, and which method fits this business best.")
    tabs = st.tabs(["VC method", "Multiples", "DCF", "Scorecard and Berkus", "Lender P/B"])
    with tabs[0]:
        concept_notes([C["vc"]])
        a, b = st.columns(2)
        CO["exit_mult"] = a.number_input(f"Exit multiple on year-3 {CO['metric'].lower()} (×)", value=float(CO["exit_mult"]), step=0.5)
        CO["roi"] = b.slider("Investor's required money multiple (×)", 2.0, 20.0, float(CO["roi"]), 0.5)
        d = compute(CO)
        c = st.columns(4)
        c[0].metric("Growth needed a year (CAGR)", pct(d["cagr"])); c[1].metric("Exit value", cr(d["exit"], 1))
        c[2].metric(f"Pre-money at {CO['roi']:.1f}×", cr(d["pre3"], 1)); c[3].metric("Pre-money at 10×", cr(d["pre10"], 1))
        note(f"The founders ask **{cr(CO['pre'], 1)}**. At {CO['roi']:.1f}× the VC method gives {cr(d['pre3'], 1)}; at 10×, {cr(d['pre10'], 1)}. "
             f"Their plan needs **{pct(d['cagr'], 0)} growth every year for three years**.")
        record("pre3", "3 · What is it worth?", f"VC method pre-money at {CO['roi']:.1f}× (₹ cr)", d["pre3"]); record("pre10", "3 · What is it worth?", "VC method pre-money at 10× (₹ cr)", d["pre10"])
    with tabs[1]:
        concept_notes([C["mult"]])
        a, b, c3 = st.columns(3)
        CO["mult_basis"] = a.number_input(f"Metric ({CO['mult_label']}) basis, ₹ cr", value=float(CO["mult_basis"]))
        CO["mult_lo"] = b.number_input("Low multiple, after discount", value=float(CO["mult_lo"]), format="%.3f")
        CO["mult_hi"] = c3.number_input("High multiple, after discount", value=float(CO["mult_hi"]), format="%.3f")
        d = compute(CO)
        c = st.columns(3)
        c[0].metric("Value: low", cr(d["mlo"], 1)); c[1].metric("Value: high", cr(d["mhi"], 1)); c[2].metric("Multiple implied by the pre-money asked", f"{d['impl']:.3f} {CO['mult_label']}")
        record("mult", "5 · Is the multiple real?", "Multiples range (₹ cr)", f"{d['mlo']:.1f} – {d['mhi']:.1f}", "txt"); record("impl", "5 · Is the multiple real?", "Multiple implied by the ask", d["impl"], "num")
        source_box("impl", "Which listed peer, and why this discount?")
    with tabs[2]:
        concept_notes([C["dcf"]])
        d = compute(CO)
        c = st.columns(4)
        c[0].metric("PV of years 1–3", cr(d["pv13"])); c[1].metric("PV of terminal value", cr(d["pvtv"]))
        c[2].metric("DCF value", cr(d["dcf"])); c[3].metric("Share from terminal value", pct(d["tvshare"], 0))
        if is_lender():
            note(f"Counting **all profit as cash** (the Valuation Lab's shortcut) gives {cr(d['dcf_lab'], 1)}; counting only the cash left after growing the book gives {cr(d['dcf'], 1)}.", "warn")
        gs = np.linspace(0.0, min(CO["rate"] - 0.02, 0.10), 6); rs = np.linspace(max(CO["rate"] - 0.10, gs[-1] + 0.03), CO["rate"] + 0.10, 6)
        grid = [[d["dcf_fn"](r, gg) for gg in gs] for r in rs]
        st.markdown("**How sensitive is the DCF? (rows: discount rate · columns: terminal growth)**")
        st.dataframe(pd.DataFrame(grid, index=[pct(r, 0) for r in rs], columns=[pct(g, 1) for g in gs]).style.format("{:.1f}").background_gradient(cmap="Blues"), width="stretch")
        record("dcf", "3 · What is it worth?", "DCF value (₹ cr)", d["dcf"])
    with tabs[3]:
        concept_notes([C["score"]])
        avg = st.number_input("Average seed pre-money of similar deals (₹ cr)", value=20.0, step=1.0)
        cols = st.columns(len(SCORE_W)); tot = 0
        for i, (lab, w) in enumerate(SCORE_W):
            s = cols[i].slider(f"{lab} ({int(w * 100)}%)", 0.5, 1.5, 1.0, 0.05, key=f"sc_{i}")
            tot += w * s
        st.metric("Scorecard value", cr(avg * tot, 1), help=f"₹{avg:.0f} cr × weighted score {tot:.2f}")
        st.markdown("**Berkus:** up to ₹2 cr for each milestone reached (an illustrative Indian adaptation)")
        bc = st.columns(5); bt = 0
        for i, lab in enumerate(["Sound idea", "Prototype", "Quality team", "Strategic partners", "First sales"]):
            bt += bc[i].slider(lab, 0.0, 2.0, 1.0, 0.25, key=f"bk_{i}")
        st.metric("Berkus value", cr(bt, 1))
        sticky("⚠️ Both are **judgement methods** for startups with no numbers yet. Compare their answers with the DCF: if they're far apart, which do you trust?", "blue")
        st.session_state.score_val = avg * tot
        record("score", "3 · What is it worth?", "Scorecard value (₹ cr)", avg * tot)
    with tabs[4]:
        concept_notes([C["pb"]])
        if not is_lender():
            st.info("Price-to-book suits lenders (KiranaCredit). For this startup, use the other methods.")
        else:
            a, b, c3 = st.columns(3)
            L = a.slider("Credit losses (% of loans a year)", 0.0, 8.0, 4.0, 0.5)
            ke = b.slider("Cost of equity", 0.10, 0.25, 0.18, 0.005); g = c3.slider("Growth", 0.0, 0.15, 0.10, 0.005)
            roa = 22 - 9 - L - 5; roe = roa / 100 * (1 + CO["own_de"]) * 0.75; pb = (roe - g) / (ke - g) if ke > g else float("nan")
            book = CO["book_now"] / (1 + CO["own_de"])
            c = st.columns(4)
            c[0].metric("Return on assets", f"{roa:.1f}%"); c[1].metric("ROE after tax", pct(roe)); c[2].metric("Justified P/B", f"{pb:.2f}×"); c[3].metric("Value", cr(pb * book, 1))
            st.caption("Per ₹100 lent: interest 22 − funding 9 − costs 5 − losses = ROA. ROE = ROA × (1 + D/E) × (1 − 25% tax).")
            need = g + CO["pre"] / book * (ke - g)
            note(f"The ₹{CO['pre']:.0f} cr ask needs P/B {CO['pre'] / book:.1f}×, which needs an ROE of **{need * 100:.0f}%**. At zero losses, ROE tops out at {(22 - 9 - 5) / 100 * (1 + CO['own_de']) * 0.75 * 100:.0f}%.")
            record("pb", "3 · What is it worth?", "Lender value at chosen losses (₹ cr)", pb * book)
    disconfirm("If you could show the investor only one method, which would you choose for this business model, and why?")
    st.text_area("Your judgement: which method fits best, and what range would you defend?", key="j_val", height=80)
    nextstep("**12 · Exit routes**: how does the investor get paid? Then **13 · Risk** turns your ranges into a spread of values.")


# ------------------------------------------------------------------ 8 · risk
def p_risk(d):
    st.header("13 · Risk: Monte Carlo and sensitivity")
    howto("replace single guesses with ranges, run 10,000 possible futures, and find the assumption that moves value most.",
          "the question isn't 'what is it worth?' but 'how often is the price justified?'",
          "P10, median, P90, the chance the value reaches the pre-money asked, and your most sensitive input.")
    concept_notes([C["mc"], C["tornado"]])
    a1, m1, b1, a2, m2, b2 = CO["mc"]
    c1, c2 = st.columns(2)
    y = c1.slider(f"Year-3 {CO['metric'].lower()} range (₹ cr): lowest – highest", 0.0, float(max(b1 * 2, 10)), (float(a1), float(b1)), 0.5)
    ym = c1.slider("Most likely", float(y[0]), float(max(y[1], y[0] + 0.1)), float(min(max(m1, y[0]), max(y[1], y[0] + 0.1))), 0.5)
    mlt = c2.slider("Exit multiple range (×): lowest – highest", 0.5, float(max(b2 * 2, 10)), (float(a2), float(b2)), 0.5)
    mm = c2.slider("Most likely multiple", float(mlt[0]), float(max(mlt[1], mlt[0] + 0.1)), float(min(max(m2, mlt[0]), max(mlt[1], mlt[0] + 0.1))), 0.5)
    CO["mc"] = (y[0], ym, y[1], mlt[0], mm, mlt[1]); d = compute(CO)
    f = fig_base(330)
    f.add_histogram(x=d["mc"], nbinsx=40, marker_color=PUR, name="Simulated pre-money")
    f.add_vline(x=CO["pre"], line_color=RED, line_width=3, annotation_text=f"Pre-money asked ₹{CO['pre']:.0f} cr", annotation_font_color=RED)
    for v, lab in [(d["p10"], "P10"), (d["p50"], "Median"), (d["p90"], "P90")]:
        f.add_vline(x=v, line_dash="dash", line_color=GREY, annotation_text=lab)
    f.update_layout(title=f"10,000 simulated {st.session_state.name}s (investor wants {CO['roi']:.1f}×)", xaxis_title="Pre-money (₹ cr)", yaxis_title="Runs", showlegend=False)
    st.plotly_chart(f, width="stretch")
    c = st.columns(4)
    c[0].metric("P10", cr(d["p10"], 1)); c[1].metric("Median", cr(d["p50"], 1)); c[2].metric("P90", cr(d["p90"], 1)); c[3].metric("Runs at or above the pre-money asked", pct(d["pask"], 0))
    predict("pask", "In what share of the 10,000 futures is the asked price justified?", "decimal, e.g. 0.3", d["pask"], "pct", tol=0.15)
    record("mc", "4 · How wide is the range?", "P10 · median · P90 (₹ cr)", f"{d['p10']:.1f} · {d['p50']:.1f} · {d['p90']:.1f}", "txt"); record("pask", "4 · How wide is the range?", "Share of runs at or above the pre-money asked", d["pask"], "pct")
    st.subheader("Which assumption moves the DCF most? (each input ±20%)")
    base = d["dcf"]; out = []
    for key, lab in [("y3", f"Year-3 {CO['metric'].lower()}"), ("ebit", "EBIT margin"), ("rate", "Discount rate"), ("g", "Terminal growth"), ("capex", "Capex"), ("nwc", "Working capital"), ("book_inc", "Loan book growth")]:
        if is_lender() and key in ("ebit", "capex", "nwc"): continue
        if CO[key] == 0: continue
        lo = dict(CO); hi = dict(CO); lo[key] = CO[key] * 0.8; hi[key] = CO[key] * 1.2
        out.append((lab, compute(lo)["dcf"] - base, compute(hi)["dcf"] - base))
    out.sort(key=lambda r: abs(r[2] - r[1]))
    f2 = fig_base(320)
    f2.add_bar(y=[r[0] for r in out], x=[r[1] for r in out], orientation="h", name="Input −20%", marker_color=RED)
    f2.add_bar(y=[r[0] for r in out], x=[r[2] for r in out], orientation="h", name="Input +20%", marker_color=TEAL)
    f2.update_layout(barmode="overlay", title=f"Change in DCF value from {cr(base, 1)}", xaxis_title="₹ crore"); st.plotly_chart(f2, width="stretch")
    top = out[-1][0]
    note(f"The longest bar is **{top}**: that's the assumption you must defend with evidence. Put it in your pitch as 'the one number'.")
    record("one", "4 · How wide is the range?", "The one number (most sensitive input)", top, "txt")
    disconfirm("Do your two ranges move together (fast growth usually comes with a high multiple)? If so, the real spread is wider than this chart.")
    st.text_area("Your judgement: is the risk acceptable at the asked price? What would you need to see to narrow the range?", key="j_risk", height=80)
    nextstep("**14 · Regulation**: the gate no simulation can average away.")

# ------------------------------------------------------------------ 9 · regulation
REG = {
 "Payments": dict(lic="RBI authorisation as a payment aggregator (merchants' money passes through you)",
   cond=["Minimum net worth at application, rising over the first three years", "Merchant due diligence (KYC) and escrow of merchants' funds",
         "Payment data stored only in India", "Fraud and dispute handling; customer grievance redress"],
   loss="Who loses if a merchant is a fraud, or money is stuck in escrow?"),
 "Lending (NBFC)": dict(lic="RBI registration as an NBFC, or lending only through a regulated bank or NBFC partner",
   cond=["Net owned funds requirement (being raised under RBI's scale-based rules)", "RBI digital lending directions: loans on a regulated lender's books; key fact statement; cooling-off period",
         "First loss default guarantee by a fintech partner capped at 5% of the portfolio", "Fair recovery practices; no harassment by recovery agents"],
   loss="Who bears the first loss on a bad loan, and how much capital backs it?"),
 "Robo-advice": dict(lic="SEBI registration as an investment adviser",
   cond=["Qualification and net worth requirements", "Fee limits and fee-only advice (advice kept separate from selling products)",
         "Suitability: risk profiling before advice; algorithms must be auditable", "Client money not held by the adviser"],
   loss="Who loses if the algorithm gives unsuitable advice in a market crash?"),
 "Embedded insurance": dict(lic="IRDAI registration as a corporate agent (or web aggregator), tied to licensed insurers",
   cond=["Limits on how many insurers a corporate agent may work with", "No pre-ticked boxes: the customer must actively choose cover",
         "Commission disclosure; no mis-selling at checkout", "Claims handled by the insurer within set timelines"],
   loss="Who loses if a customer didn't know they bought cover, or a claim is refused?"),
}


def p_reg(d):
    st.header("14 · Regulation: gate, cost or moat?")
    howto("map the licence your startup needs, its cost and time, and decide what the Regulator Panel would say.",
          "a 'no' from the regulator ends the business, whatever the valuation.",
          "licence, months and cost to comply, the adjusted runway, and your regulator's verdict with reasons.")
    concept_notes([C["reg"]])
    r = REG.get(CO["model"], dict(lic=CO.get("licence", ""), cond=["Add the conditions that apply to your business"], loss="Who loses when things go wrong?"))
    st.subheader(f"Licence: {r['lic']}")
    sticky("🔵 Rules change often. Treat this as a checklist to **verify** on the RBI, SEBI or IRDAI website, not as legal advice.", "blue")
    state = st.session_state.reg
    for i, cnd in enumerate(r["cond"]):
        state[f"c{i}"] = st.checkbox(cnd, value=state.get(f"c{i}", False), key=f"reg_c{i}", help="Tick when your pitch shows how you meet it")
    st.markdown(f"**The question the panel will ask:** {r['loss']}")
    st.text_area("Your answer", key="reg_loss", height=70)
    st.subheader("What does compliance do to the plan?")
    a, b, c3 = st.columns(3)
    months = a.number_input("Months to get licensed", value=int(state.get("months", 9)), step=1)
    cost = b.number_input("Extra compliance cost a month (₹ lakh)", value=float(state.get("cost", 6.0)), step=1.0)
    cap = c3.number_input("Extra capital to lock up (₹ cr)", value=float(state.get("cap", 0.0)), step=1.0)
    state.update(months=months, cost=cost, cap=cap)
    if not is_lender():
        rw = CO["cash_l"] / (d["burn"] + cost) if d["burn"] + cost > 0 else float("nan")
        ask2 = ((d["burn"] + cost) * 18 * 1.2 - CO["cash_l"]) / 100 + cap
        c = st.columns(3)
        c[0].metric("Runway with compliance", f"{rw:.1f} months", delta=f"{rw - d['runway']:.1f}")
        c[1].metric("Ask with compliance", cr(ask2), delta=f"{ask2 - d['ask']:+.2f} cr", delta_color="inverse")
        c[2].metric("Licence arrives in", f"{months} months", delta="before cash runs out" if months < rw else "AFTER cash runs out", delta_color="normal" if months < rw else "inverse")
        if months >= rw:
            note("The licence arrives **after the cash runs out**. Either raise more, find a licensed partner, or change the model.", "warn")
        record("ask_c", "2 · Is the ask sensible?", "The ask including compliance (₹ cr)", ask2)
    else:
        st.metric("Equity ask including extra capital", cr(d["ask"] + cap))
    kind = st.multiselect("For this startup, the regulation is a…", ["Gate", "Cost", "Moat"], default=state.get("kind", ["Gate", "Cost"]), key="reg_kind")
    state["kind"] = kind
    st.subheader("Data protection")
    for i, t in enumerate(["Consent before collecting personal data (India's Digital Personal Data Protection Act, 2023)", "Use data only for the stated purpose",
                           "Explain automated decisions (credit scores, advice) to customers", "Store payment data in India"]):
        st.checkbox(t, key=f"dp{i}")
    st.subheader("⚖️ Your Regulator Panel verdict")
    v = st.radio("Verdict", ["Clear", "Conditional", "Red flag"], index=["Clear", "Conditional", "Red flag"].index(state.get("verdict", "Conditional")), horizontal=True, key="reg_v")
    why = st.text_input("Condition or reason (one line)", value=state.get("why", ""), key="reg_why")
    state.update(verdict=v, why=why)
    record("reg", "7 · Decide", "Regulator verdict", f"{v}: {why}" if why else v, "txt")
    if v == "Red flag":
        note("A **Red flag** is a gate: the Investment Committee may not invest until it is cleared, whatever the valuation.", "warn")
    disconfirm("If the rule tightened tomorrow (see Shock cards), would your business still work? What is plan B: a partner licence?")
    nextstep("**15 · Fraud and cyber risk**.")


# ------------------------------------------------------------------ 10 · ecosystem
def p_eco(d):
    st.header("17 · Ecosystem and competition")
    howto("score where a lasting advantage could come from, and map the partners you depend on.",
          "fintech markets with free switching rarely stay winner-takes-all.",
          "your moat score, your biggest dependency, and the void you fill.")
    concept_notes([C["net"], C["void"]])
    e = st.session_state.eco
    st.subheader("Moat scorecard (0 = none, 5 = very strong)")
    items = [("net", "Network effects: does each new user attract others?"), ("data", "Data advantage: does your data improve the product?"),
             ("switch", "Switching costs: is it painful to leave you?"), ("brand", "Trust and brand"), ("licence", "Licence or partnership hard to copy"),
             ("multi", "Multi-homing: customers easily use rivals at the same time (counts AGAINST you)")]
    cols = st.columns(3); sc = {}
    for i, (k, lab) in enumerate(items):
        sc[k] = cols[i % 3].slider(lab, 0, 5, int(e.get(k, 2)), key=f"eco_{k}")
    e.update(sc)
    moat = sc["net"] + sc["data"] + sc["switch"] + sc["brand"] + sc["licence"] - sc["multi"]
    f = go.Figure(go.Scatterpolar(r=[sc[k] for k, _ in items] + [sc["net"]], theta=["Network", "Data", "Switching", "Trust", "Licence", "Multi-homing (−)", "Network"],
                                  fill="toself", line_color=NAVY))
    f.update_layout(height=340, polar=dict(radialaxis=dict(range=[0, 5])), margin=dict(t=20, b=20), font=dict(size=14), showlegend=False)
    a, b = st.columns([1.2, 1])
    a.plotly_chart(f, width="stretch")
    with b:
        st.metric("Moat score", f"{moat} / 25")
        note("Below 8: compete on execution and price; investors will discount your multiple. Above 15: you can argue for a premium, with evidence." if moat < 15 else
             "A strong moat claim: be ready with evidence for each score, especially network and data.")
    st.subheader("Which institutional void do you fill, and who else could fill it?")
    v = st.multiselect("The void", ["Trust (safe payment between strangers)", "Information (no credit record)", "Access (ignored by banks)", "Advice (no affordable adviser)", "Protection (no simple insurance)"],
                       default=e.get("void", []), key="eco_void"); e["void"] = v
    w = st.multiselect("Who could fill it instead?", ["The state (like UPI, Aadhaar)", "Banks", "Big tech platforms", "Other startups"], default=e.get("who", []), key="eco_who"); e["who"] = w
    st.subheader("Your partner map")
    partners = {"Payments": ["Sponsor bank", "NPCI / UPI", "Card networks", "Merchants"], "Lending (NBFC)": ["Co-lending bank", "Credit bureaus", "Account aggregators", "Distributors (FMCG)"],
                "Robo-advice": ["Mutual funds (AMCs)", "Exchanges / depositories", "Bank (for payments)", "KYC agencies"], "Embedded insurance": ["Insurers", "E-commerce platforms", "Payment gateway", "Claims partners"]}.get(CO["model"], ["Partner 1", "Partner 2", "Partner 3"])
    dot = "digraph { rankdir=LR; node [shape=box, style=filled, fillcolor=\"#EEF1FA\", fontname=Helvetica]; " + f"\"{st.session_state.name}\" [fillcolor=\"#213F9A\", fontcolor=white]; "
    dot += " ".join(f"\"{p}\" -> \"{st.session_state.name}\";" for p in partners) + " }"
    st.graphviz_chart(dot)
    dep = st.selectbox("Your single biggest dependency", partners, key="eco_dep")
    record("moat", "5 · Is the multiple real?", "Moat score (out of 25)", moat, "int"); record("dep", "5 · Is the multiple real?", "Biggest dependency", dep, "txt")
    disconfirm(f"If {dep} changed its terms tomorrow, what happens to your unit economics?")
    st.text_area("Your judgement: what is your real advantage, and how long will it last?", key="j_eco", height=80)
    nextstep("**18 · Stakeholders**.")


# ------------------------------------------------------------------ 11 · stakeholders
STAKE = [("Investors", "Return and an exit", "Losing money; founders owning too little"), ("Regulator (RBI, SEBI or IRDAI)", "Safe customers and a stable system", "Mis-selling, defaults, data misuse"),
         ("Partner bank or insurer", "Volume at low risk", "Carrying losses you created"), ("Customers", "Cheap, simple, trustworthy service", "Hidden charges, lost money, data leaks"),
         ("Politicians and government", "Jobs, inclusion, growth", "Debt traps, foreign control, a firm too big to discipline"), ("Employees and founders", "Mission and a share of value", "Running out of cash; losing control")]


def p_stake(d):
    st.header("18 · Stakeholders: who can stop you, and who cares?")
    howto("place each stakeholder by power and interest, say what each wants and fears, and plan your answer.",
          "a startup that pleases investors but alarms regulators or politicians doesn't survive (ask Ant).",
          "your power–interest map, the most dangerous stakeholder, and your response.")
    concept_notes([C["stake"]])
    s = st.session_state.stake; pts = []
    for i, (n, want, fear) in enumerate(STAKE):
        with st.expander(f"{n}: wants {want.lower()}; fears {fear.lower()}", expanded=(i < 2)):
            a, b, c3 = st.columns(3)
            pw = a.slider("Power over you (1–5)", 1, 5, s.get(f"p{i}", 3), key=f"st_p{i}"); it = b.slider("Interest in you (1–5)", 1, 5, s.get(f"i{i}", 3), key=f"st_i{i}")
            sp = c3.slider("Support today (−2 opposed … +2 supportive)", -2, 2, s.get(f"s{i}", 0), key=f"st_s{i}")
            s.update({f"p{i}": pw, f"i{i}": it, f"s{i}": sp})
            st.text_input("Your plan for this stakeholder (one line)", key=f"st_r{i}")
            pts.append((n, pw, it, sp))
    f = fig_base(380)
    f.add_shape(type="line", x0=3, x1=3, y0=0.5, y1=5.5, line=dict(color=GREY, dash="dot")); f.add_shape(type="line", x0=0.5, x1=5.5, y0=3, y1=3, line=dict(color=GREY, dash="dot"))
    f.add_scatter(x=[p[2] for p in pts], y=[p[1] for p in pts], mode="markers+text", text=[p[0].split(" (")[0] for p in pts], textposition="top center",
                  marker=dict(size=22, color=[RED if p[3] < 0 else (GRN if p[3] > 0 else GREY) for p in pts]))
    for x, y, t in [(1.2, 5.3, "Keep satisfied"), (4.8, 5.3, "Manage closely"), (1.2, 0.7, "Monitor"), (4.8, 0.7, "Keep informed")]:
        f.add_annotation(x=x, y=y, text=t, showarrow=False, font=dict(color=GREY))
    f.update_layout(title="Power–interest map (red = opposed, green = supportive)", xaxis=dict(title="Interest", range=[0.5, 5.5]), yaxis=dict(title="Power", range=[0.5, 5.5]), showlegend=False)
    st.plotly_chart(f, width="stretch")
    if not any(p[3] < 0 for p in pts):
        note("No stakeholder is marked as opposed yet. Move the **Support** sliders: who would object to your plan, and how strongly?", "big")
        danger = "Not yet identified"
    else:
        danger = max(pts, key=lambda p: p[1] * p[2] * (1 if p[3] < 0 else 0.3))[0]
        note(f"Most dangerous right now: **{danger}** (high power and interest, least support). Your pitch should answer them directly.", "warn")
    record("danger", "7 · Decide", "Most dangerous stakeholder", danger, "txt")
    disconfirm("Where do two stakeholders want opposite things (for example investors want fast growth, the regulator wants slow, safe lending)? Which side do you choose?")
    nextstep("**19 · Team and governance**.")


# ------------------------------------------------------------------ 12 · Ant lens
ANT = {"Payments": ("Alipay: escrow solved trust online; payments became the gateway, but lending earned more by 2020.", "In India UPI's merchant fee is zero: payments alone don't pay. What is your second business?"),
       "Lending (NBFC)": ("MYbank and Huabei: data-led loans to small firms; partners funded about 98% of the loans Ant arranged, and regulators later demanded more of Ant's own capital.", "Who bears the first loss on your loans, and how much of your own capital backs them?"),
       "Robo-advice": ("Yu'e Bao: pooled small balances from ₹1 equivalent, paid more than banks, became the world's largest money market fund, and regulators ordered it to shrink.", "How do customers get their money back on a bad day, and when does your size become the regulator's problem?"),
       "Embedded insurance": ("Return-shipping cover sold inside the purchase for about RMB 0.50 a policy, priced by data, claims mostly automatic.", "Is the customer choosing the cover, or is it being chosen for them? How fast are claims paid?")}


def p_ant(d):
    st.header("20 · The Ant Financial lens")
    howto("compare your startup with the Ant business closest to it, and decide what you'd do differently.",
          "Ant built all four of these businesses, grew faster than its regulators, and was stopped. Its lessons are cheap to learn second-hand.",
          "the Ant lesson for your model and one change to your plan.")
    a, q = ANT.get(CO["model"], ("Pick the closest Ant business in the company file.", "What would you do differently?"))
    c1, c2 = st.columns(2)
    with c1: sticky(f"🐜 **Closest Ant business:** {CO['ant']}<br>{a}", "yel", big=True)
    with c2: sticky(f"❓ **Your question:** {q}", "pink", big=True)
    st.markdown("**What happened to Ant after it grew:** payment firms had to hold 100% of customer funds (2019); a $34.5 billion share sale was halted days before listing (Nov 2020) after its founder publicly criticised regulators; "
                "the group was restructured; a fine of RMB 7.12 billion followed (July 2023). In India, Ant had sold its whole Paytm stake by August 2025.")
    st.text_area("What did Ant do well that you will copy?", key="ant_copy", height=70)
    st.text_area("What did Ant do that you will avoid?", key="ant_avoid", height=70)
    ch = st.text_input("Your one change to the plan, and the number that proves it", key="ant_change")
    record("ant", "7 · Decide", "Change after the Ant lens", ch, "txt")
    nextstep("**21 · Shock cards**: test the plan under pressure.")


# ------------------------------------------------------------------ 13 · shocks
SHOCKS = [
 ("Funding winter", "Investors now want 5× their money and exit multiples fall by 30%.", lambda c: c.update(roi=max(c["roi"], 5.0), exit_mult=c["exit_mult"] * 0.7,
     mc=(c["mc"][0], c["mc"][1], c["mc"][2], c["mc"][3] * 0.7, c["mc"][4] * 0.7, c["mc"][5] * 0.7))),
 ("Price war", "A big-tech rival offers the same product free for a year. Your revenue falls 15% and year-3 revenue by 25%.", lambda c: c.update(rev_m=c["rev_m"] * 0.85, y3=c["y3"] * 0.75, y3_rev=c["y3_rev"] * 0.75)),
 ("Fraud wave", "Fraud and disputes rise: variable costs up 15%.", lambda c: c.update(var_m=c["var_m"] * 1.15)),
 ("Rates up 2 points", "Interest rates rise: your discount rate rises by 2 points.", lambda c: c.update(rate=c["rate"] + 0.02)),
 ("Tighter capital rule (lenders)", "The regulator caps your leverage: debt ÷ equity falls from 3 to 2, so each loan needs more equity.", lambda c: c.update(own_de=min(c["own_de"], 2.0) if c["own_de"] else 0)),
 ("No pre-ticked boxes (insurance)", "Customers must actively choose cover at checkout: attach rate and revenue halve.", lambda c: c.update(rev_m=c["rev_m"] * 0.5 if c["model"] == "Embedded insurance" else c["rev_m"], y3=c["y3"] * (0.5 if c["model"] == "Embedded insurance" else 1))),
 ("Fee cap (advice)", "The fee on money managed is capped lower: revenue falls 20%.", lambda c: c.update(rev_m=c["rev_m"] * (0.8 if c["model"] == "Robo-advice" else 1), y3=c["y3"] * (0.8 if c["model"] == "Robo-advice" else 1))),
 ("Partner walks away", "Your biggest partner changes terms: variable costs up 25% for a year.", lambda c: c.update(var_m=c["var_m"] * 1.25)),
]


def p_shock(d):
    st.header("21 · Shock cards: decide under pressure")
    howto("draw (or let your professor deal) a shock, see what it does to the numbers, and decide how to respond.",
          "plans meet surprises; investors back founders who respond with numbers, not panic.",
          "the shock, your response, your confidence and the number that justifies it.")
    names = [s[0] for s in SHOCKS]
    a, b = st.columns([2, 1])
    pick = a.selectbox("Choose a shock (or draw one at random)", names, key="sh_pick")
    if b.button("🎲 Draw a random shock"):
        pick = names[np.random.default_rng().integers(len(names))]; st.session_state["sh_drawn"] = pick
    pick = st.session_state.get("sh_drawn", pick)
    name, desc, fn = next(s for s in SHOCKS if s[0] == pick)
    sticky(f"⚡ **{name}.** {desc}", "org", big=True)
    c2 = json.loads(json.dumps(CO, default=list)); c2["mc"] = tuple(c2["mc"]); fn(c2); d2 = compute(c2)
    rows = [("Runway (months)", d["runway"], d2["runway"], "mo"), ("The ask", d["ask"], d2["ask"], "cr"), ("VC method pre-money", d["pre3"], d2["pre3"], "cr"),
            ("DCF value", d["dcf"], d2["dcf"], "cr"), ("Median simulated value", d["p50"], d2["p50"], "cr"), ("Runs at or above the pre-money asked", d["pask"], d2["pask"], "pct")]
    st.dataframe(pd.DataFrame([(r[0], fmtv(r[1], r[3]), fmtv(r[2], r[3])) for r in rows], columns=["", "Before", "After the shock"]), hide_index=True, width="stretch")
    resp = st.radio("Your response", ["Hold course", "Cut burn", "Raise more now", "Lower the price", "Find a partner", "Pivot the model"], horizontal=True, key="sh_resp")
    conf = st.slider("How sure are you this is right? (%)", 50, 100, 70, 5, key="sh_conf")
    why = st.text_input("Why (with at least one number from the table)", key="sh_why")
    if st.button("Log my response"):
        st.session_state.shocks.append(dict(shock=name, response=resp, conf=conf, why=why)); st.success("Logged. Try another shock, or move to the decision.")
    if st.session_state.shocks:
        st.dataframe(pd.DataFrame(st.session_state.shocks), hide_index=True, width="stretch")
    nextstep("**22 · Decision**.")

# ================================================================== v2 tabs: go-to-market, retention, plan, term sheet, exits, fraud, ethics, governance
if "ex" not in st.session_state: st.session_state.ex = {}

GTM = {
    "TapRupee": dict(gm=0.50, c1=0.30, c=0.15, ch=[("Field sales agents", 1500, 0.5), ("Bank and distributor partners", 900, 0.3), ("Digital and referral", 400, 0.2)],
                     vol_label="Payments processed a year (₹ cr)", vol=10800.0, loss=0.01, kind="payments"),
    "KiranaCredit": dict(gm=0.40, c1=0.20, c=0.10, ch=[("FMCG distributor partners", 3000, 0.5), ("Own field officers", 6000, 0.3), ("Store-to-store referral", 1500, 0.2)],
                         vol_label="Loan book (₹ cr)", vol=40.0, loss=0.5, kind="lending"),
    "NiveshBot": dict(gm=0.70, c1=0.35, c=0.25, ch=[("Digital ads", 1500, 0.5), ("Finfluencer partnerships", 1000, 0.3), ("Employer tie-ups", 800, 0.2)],
                      vol_label="Money managed, AUM (₹ cr)", vol=240.0, loss=0.02, kind="robo"),
    "SurakshaNow": dict(gm=0.63, c1=0.50, c=0.30, ch=[("E-commerce checkout partners", 60, 0.7), ("Travel and ticketing apps", 80, 0.2), ("Own digital marketing", 250, 0.1)],
                        vol_label="Premium sold a year (₹ cr)", vol=6.5, loss=2.0, kind="insurance"),
}
def G(): return GTM.get(st.session_state.name, GTM["TapRupee"])
def EX(): return st.session_state.ex


def table(key, default_rows, **kw):
    """Editable table that survives reruns and save/load."""
    ex = EX()
    if key + "_init" not in ex: ex[key + "_init"] = ex.get(key + "_out", default_rows)
    df = st.data_editor(pd.DataFrame(ex[key + "_init"]), key=f"de_{key}", hide_index=True, width="stretch", **kw)
    ex[key + "_out"] = json.loads(df.to_json(orient="records"))
    return df


def rows(key, default_rows): return pd.DataFrame(EX().get(key + "_out", default_rows))


def gm_now():
    if not is_lender() and CO["rev_m"] > 0: return (CO["rev_m"] - CO["var_m"]) / CO["rev_m"]
    return G()["gm"]


def ch_default(): return [{"Channel": a, "CAC (₹)": b, "Share of new customers": s} for a, b, s in G()["ch"]]


def blended_cac():
    df = rows("gtm", ch_default())
    w = df["Share of new customers"].astype(float); s = w.sum()
    return float((df["CAC (₹)"].astype(float) * w).sum() / s) if s > 0 else float("nan")


def churn():
    r = EX().get("ret", {}); g = G()
    return r.get("c1", g["c1"]), r.get("c", g["c"]), r.get("disc", 0.15)


def retained(years=5):
    c1, c, _ = churn()
    return np.array([1.0] + [(1 - c1) * (1 - c) ** (t - 1) for t in range(1, years + 1)])


def ltv5():
    c1, c, disc = churn(); r = retained(5)
    return sum(CO["arpu_now"] * (1 + CO["arpu_growth"]) ** (t - 1) * gm_now() * r[t - 1] / (1 + disc) ** t for t in range(1, 6))


def plan_numbers(d):
    """Bottom-up three-year plan for non-lenders: customers, marketing, fixed costs, EBITDA, cash."""
    rev = np.array(d["tadka"]["rev"], dtype=float); t = np.arange(1, 4)
    _, c, _ = churn(); cac = blended_cac(); gm = gm_now(); fg = EX().get("fg", 0.25)
    arpu = CO["arpu_now"] * (1 + CO["arpu_growth"]) ** t
    N = np.concatenate([[CO["cust_now"]], rev * 1e7 / arpu])
    lost = N[:-1] * c; adds = np.maximum(N[1:] - (N[:-1] - lost), 0)
    mkt = adds * cac / 1e7; fixed = CO["fixed_m"] * 12 / 100 * (1 + fg) ** t; contrib = rev * gm
    ebitda = contrib - fixed - mkt
    tax = np.maximum(ebitda - rev * CO["dep"], 0) * 0.25 + 0.0
    cf = ebitda - tax - rev * CO["capex"] - rev * CO["nwc"]
    cash0 = CO["cash_l"] / 100 + d["ask"]; cum = cash0 + np.cumsum(cf)
    return dict(t=t, rev=rev, N=N, lost=lost, adds=adds, mkt=mkt, fixed=fixed, contrib=contrib, ebitda=ebitda, tax=tax, cf=cf, cash0=cash0, cum=cum,
                need=max(-cum.min(), 0.0), margin3=ebitda[2] / rev[2] if rev[2] else float("nan"))


C.update({
 "file": dict(t="One company file, many models",
   plain="A model is only as good as its inputs. Every tab reads this one file, so each input is an **assumption** you must be able to defend: where it came from, and what happens if it is wrong. Inputs are of three kinds: **facts** (today's revenue, cash), **estimates** (market size, churn) and **choices** (the price you ask, the discount rate).",
   formula=[r"1 \text{ crore} = 100 \text{ lakh} = 10^7 \text{ rupees}", r"\text{Annual revenue (₹ cr)} = \text{Monthly revenue (₹ lakh)} \times 12 \div 100"],
   analogy="A recipe card: the dish (the valuation) can't be better than the ingredients you measure in.",
   india="Indian startup decks often mix lakh, crore and million in one slide; investors spot the mismatch at once.",
   trap="Changing an input to get the answer you want, instead of because the evidence changed."),
 "gtm": dict(t="Go-to-market: channels and CAC",
   plain="**CAC** (customer acquisition cost) is what you spend to win one paying customer: salaries, commissions, ads and offers, divided by customers won. Each channel has its own CAC; the **blended CAC** is the weighted average. **Payback** is how many months of contribution repay it.",
   formula=[r"\text{Blended CAC} = \sum_i w_i \times \text{CAC}_i", r"\text{Payback (months)} = \frac{\text{CAC}}{\text{contribution per customer a month}}"],
   analogy="Opening a tea stall: the rent for the corner spot is your CAC. A busy corner costs more but fills faster; is the extra footfall worth it?",
   india="Indian payment firms built merchant networks with large field-sales teams; cashback wars on UPI apps were CAC in disguise.",
   trap="Quoting the cheapest channel's CAC as if every customer will come through it."),
 "ret": dict(t="Retention, churn and lifetime value",
   plain="**Churn** is the share of customers who leave in a year; **retention** is the rest. First-year churn is usually higher than later churn. **Lifetime value (LTV)** adds up the contribution a customer brings over the years they stay, discounted. Healthy businesses have LTV at least 3× CAC.",
   formula=[r"r_1 = 1 - c_1,\quad r_t = r_1 (1-c)^{t-1}", r"\text{LTV}_5 = \sum_{t=1}^{5} \frac{\text{ARPU}_t \times \text{margin} \times r_{t-1}}{(1+k)^t}"],
   analogy="A leaky bucket: you can pour faster (more marketing) or fix the holes (retention). Fixing holes is cheaper.",
   india="Indian app businesses report high first-month drop-offs once cashback stops; insurance renewals are the real test for embedded covers.",
   trap="Using later-year churn for brand-new customers, which overstates LTV."),
 "plan": dict(t="The three-year plan: P&L and cash",
   plain="Revenue minus variable costs gives **contribution**; minus fixed costs and marketing gives **EBITDA**; minus tax, capex and working capital gives **cash flow**. The lowest point of cumulative cash, the **trough**, is the money the startup really needs.",
   formula=[r"\text{EBITDA} = \text{Revenue} \times \text{margin} - \text{Fixed} - \text{Marketing}", r"\text{Funding need} = \max(0, -\min_t \text{Cumulative cash}_t)"],
   analogy="Planning a wedding budget: the total matters, but the month when every advance is due is when you run out of cash.",
   india="Many Indian startups raised for 18 months of runway and then cut marketing sharply in the 2022–23 funding slowdown.",
   trap="Forecasting revenue growth without the marketing spend needed to win those customers."),
 "esop": dict(t="ESOP pool and the 'option pool shuffle'",
   plain="Investors often ask that the employee stock option (ESOP) pool be created **before** their money comes in. The pool then dilutes only the founders, so the **effective pre-money** is lower than the headline.",
   formula=[r"\text{Effective pre-money} = \text{Pre-money} - \text{pool \%} \times \text{Post-money}"],
   analogy="A cake 'for the team' that is cut entirely from the founders' half, not from everyone's slice.",
   india="ESOPs are standard in Indian startup term sheets; pools of roughly 10% are common in early rounds.",
   trap="Comparing two offers on headline pre-money without checking where the pool comes from."),
 "anti": dict(t="Anti-dilution and vesting",
   plain="If the next round is priced lower (a **down round**), anti-dilution gives earlier investors extra shares. **Full ratchet** resets their price to the new low price; **broad-based weighted average** adjusts it partly. **Vesting** means founders earn their shares over time (often 4 years with a 1-year cliff).",
   formula=[r"\text{CP}_2 = \text{CP}_1 \times \frac{A + B}{A + C}"],
   analogy="Insurance for the investor's entry price, paid in the founders' shares.",
   india="Indian term sheets usually use broad-based weighted average; full ratchet is rare and a red flag for founders.",
   trap="Ignoring anti-dilution until the down round arrives."),
 "exit": dict(t="Exit routes and the power law",
   plain="An investor gets money back only at an **exit**: an IPO, a sale to a strategic buyer, a sale of shares to a later fund (secondary), or a fire sale. Most startups end in small exits; a few large ones carry the fund. The **expected multiple** weights each route by its probability.",
   formula=[r"\text{Expected multiple} = \sum_k p_k \times \frac{\text{Payout}_k}{\text{Investment}}", r"\text{IRR} \approx \text{Multiple}^{1/\text{years}} - 1"],
   analogy="A film producer: most films break even, one hit pays for the slate.",
   india="Indian fintech exits include IPOs (Paytm and PB Fintech listed in 2021) and strategic acquisitions by larger platforms.",
   trap="Valuing on the IPO scenario alone, as if it were certain."),
 "fraud": dict(t="Fraud and cyber risk",
   plain="Fintechs move money and hold personal data, so fraud and cyber incidents are **operating costs**, not rare accidents. A **risk register** lists each risk with likelihood and impact (1–5), the control, and an owner. **Expected loss** = volume exposed × loss rate.",
   formula=[r"\text{Expected loss} = \text{Volume} \times \text{Loss rate}", r"\text{Risk score} = \text{Likelihood} \times \text{Impact}"],
   analogy="A shop's CCTV and lock are cheaper than the stock that would walk out without them.",
   india="RBI rules limit a customer's liability for unauthorised electronic transactions reported quickly; the DPDP Act, 2023 allows penalties up to ₹250 crore for failing to protect personal data.",
   trap="Treating fraud as the bank's or insurer's problem when the startup's partner contract shifts losses to it."),
 "ethics": dict(t="Ethics and data use",
   plain="Fintech choices trade **revenue** against **trust** and **regulatory safety**. Consent, fair models, honest selling and humane collections are product decisions with financial consequences.",
   formula=[],
   analogy="The newspaper test: would you be comfortable if this decision were the headline tomorrow?",
   india="RBI's digital lending rules restrict apps from reading contacts and call logs; consumer-protection guidelines on dark patterns (2023) cover tricks such as sneaking items into a basket.",
   trap="Thinking 'legal' and 'trusted' are the same thing."),
 "gov": dict(t="Team and governance",
   plain="Investors back people first. **Governance** means the board, audits, controls and disclosures that stop founders' mistakes from becoming investors' losses. Weak governance is priced as a higher discount rate, or as no deal.",
   formula=[r"k_{\text{adjusted}} = k + \text{governance premium}"],
   analogy="A cricket team needs a captain, but also an umpire and a scorer nobody can bully.",
   india="Indian startups have faced public governance disputes and misreporting, and investors now ask for audit committees, independent directors and clean related-party disclosures.",
   trap="Assuming a strong founder story replaces controls."),
})


# ------------------------------------------------------------------ 2 · go-to-market
def p_gtm(d):
    st.header("2 · Go-to-market: channels and CAC")
    howto("set how the startup wins customers, what each channel costs, and how long a customer takes to repay that cost.",
          "a business that pays more to win a customer than the customer ever earns it cannot grow its way out.",
          "blended CAC and CAC payback in months.")
    concept_notes([C["gtm"]])
    c_cust = CO["arpu_now"] * gm_now()
    st.markdown(f"Each **{CO['customers_label'][:-1] if CO['customers_label'].endswith('s') else CO['customers_label']}** pays about **₹{inr_int(CO['arpu_now'])} a year**; at a {gm_now() * 100:.0f}% margin that leaves **₹{inr_int(c_cust)} a year** of contribution.")
    df = table("gtm", ch_default(), num_rows="dynamic",
               column_config={"CAC (₹)": st.column_config.NumberColumn(min_value=0, step=50), "Share of new customers": st.column_config.NumberColumn(min_value=0.0, max_value=1.0, step=0.05, format="%.2f")})
    w = df["Share of new customers"].astype(float).sum()
    if abs(w - 1) > 0.01: note(f"Shares add to {w:.2f}, not 1. The blended CAC rescales them, but fix the table.", "warn")
    cac = blended_cac(); pay = cac / (c_cust / 12) if c_cust > 0 else float("inf")
    if any("finfluencer" in str(x).lower() for x in df["Channel"]):
        note("⚠️ SEBI (2024) stops SEBI-registered firms from tying up with unregistered people who give advice or claim returns. Is your finfluencer channel legal for a registered adviser?", "warn")
    predict("payback", "How many months of contribution does it take to repay the blended CAC?", "months", pay, "mo")
    c = st.columns(3)
    c[0].metric("Blended CAC", f"₹{inr_int(cac)}")
    c[1].metric("CAC payback", f"{pay:.0f} months", delta="over 24 months: risky" if pay > 24 else "under 24 months", delta_color="inverse" if pay > 24 else "normal")
    c[2].metric("Months of runway today", "–" if is_lender() or math.isnan(d["runway"]) else f"{d['runway']:.1f}")
    f = fig_base(330)
    f.add_bar(x=df["Channel"], y=df["CAC (₹)"], marker_color=NAVY, text=[f"₹{inr_int(v)}" for v in df["CAC (₹)"]], textposition="outside", name="CAC")
    f.add_hline(y=ltv5(), line_color=GRN, line_dash="dash", annotation_text=f"5-year LTV ₹{inr_int(ltv5())}")
    f.add_hline(y=ltv5() / 3, line_color=ORG, line_dash="dot", annotation_text="LTV ÷ 3 (the healthy ceiling for CAC)")
    f.update_layout(title="CAC by channel vs lifetime value", yaxis_title="₹ per customer"); st.plotly_chart(f, width="stretch")
    record("cac", "2 · Is the ask sensible?", "Blended CAC (₹)", cac, "rs"); record("cacpay", "2 · Is the ask sensible?", "CAC payback (months)", pay, "mo")
    source_box("cac")
    if not is_lender():
        st.subheader("Pricing lever")
        a, b = st.columns(2)
        pc = a.slider("Price change", -0.30, 0.30, 0.0, 0.05, format="%.2f", key="gtm_pc")
        vc = b.slider("Customers lost (−) or gained (+) because of it", -0.50, 0.50, 0.0, 0.05, format="%.2f", key="gtm_vc")
        newc = CO["rev_m"] * (1 + pc) * (1 + vc) - CO["var_m"] * (1 + vc)
        st.write(f"Contribution a month moves from **{lakh(d['contrib'])}** to **{lakh(newc)}**; burn becomes **{lakh(CO['fixed_m'] - newc)}** a month.")
    else:
        note("For a lender the 'price' is the interest rate. RBI expects fair, transparent pricing; a higher rate also attracts riskier borrowers.", "ok")
    disconfirm("Which channel's CAC would double if competitors started paying the same partners? What happens to payback then?")
    st.text_area("Your judgement: which channel would you cut, and which would you double?", key="j_gtm", height=80)
    nextstep("**3 · Retention**: how long do customers stay?")


# ------------------------------------------------------------------ 3 · retention
def p_ret(d):
    st.header("3 · Retention: the leaky bucket")
    howto("set how many customers leave each year, then see what that does to lifetime value and to the customers you must win.",
          "growth plans that ignore churn quietly assume every customer stays forever.",
          "3-year retention, 5-year LTV and LTV ÷ CAC.")
    concept_notes([C["ret"]])
    g = G(); r0 = EX().setdefault("ret", {})
    a, b, c3 = st.columns(3)
    r0["c1"] = a.slider("First-year churn", 0.0, 0.8, float(r0.get("c1", g["c1"])), 0.05, key="ret_c1")
    r0["c"] = b.slider("Churn in later years", 0.0, 0.6, float(r0.get("c", g["c"])), 0.05, key="ret_c")
    r0["disc"] = c3.slider("Discount rate for LTV", 0.08, 0.40, float(r0.get("disc", 0.15)), 0.01, key="ret_disc")
    r = retained(5)
    predict("ret3", "Out of 100 customers who join today, how many are still here after 3 years?", "customers", r[3] * 100, "num")
    f = fig_base(320)
    f.add_scatter(x=list(range(6)), y=r * 100, mode="lines+markers+text", line=dict(color=NAVY, width=3), marker=dict(size=10),
                  text=[f"{v * 100:.0f}" for v in r], textposition="top center", showlegend=False)
    f.update_layout(title="Of 100 customers who join today, how many remain?", xaxis_title="Years", yaxis_title="Customers left", yaxis_range=[0, 110]); st.plotly_chart(f, width="stretch")
    L = ltv5(); cac = blended_cac(); lc = L / cac if cac else float("nan")
    k = st.columns(3)
    k[0].metric("Still here after 3 years", f"{r[3] * 100:.0f} of 100")
    k[1].metric("5-year LTV", f"₹{inr_int(L)}")
    k[2].metric("LTV ÷ CAC", f"{lc:.1f}×", delta="below 3: weak" if lc < 3 else "healthy", delta_color="inverse" if lc < 3 else "normal")
    record("ret3", "1 · Facts", "Customers left after 3 years (of 100)", r[3] * 100, "num"); record("ltv5", "2 · Is the ask sensible?", "LTV ÷ CAC (5-year, with churn)", lc, "x")
    source_box("ret3")
    p = plan_numbers(d) if not is_lender() else None
    if p is not None:
        st.subheader("The leaky bucket behind the founders' plan")
        f = fig_base(340)
        f.add_bar(x=[f"Year {t}" for t in p["t"]], y=p["N"][:-1] - p["lost"], name="Customers kept", marker_color=NAVY)
        f.add_bar(x=[f"Year {t}" for t in p["t"]], y=p["adds"], name="New customers to win", marker_color=ORG)
        f.add_bar(x=[f"Year {t}" for t in p["t"]], y=-p["lost"], name="Customers lost", marker_color=RED)
        f.update_layout(barmode="relative", title="Customers needed to hit the revenue plan", yaxis_title="Customers"); st.plotly_chart(f, width="stretch")
        note(f"To reach **{inr_int(p['N'][3])}** customers in year 3, the startup must win **{inr_int(p['adds'].sum())}** new ones in three years, "
             f"while losing **{inr_int(p['lost'].sum())}**. This uses the later-years churn, so it is the optimistic case.")
    disconfirm("What would first-year churn be if the cashback or free trial stopped? Where would you find evidence?")
    st.text_area("Your judgement: is this startup's problem pouring (acquisition) or holes (retention)?", key="j_ret", height=80)
    nextstep("**4 · Market size**: how big can this get?")


# ------------------------------------------------------------------ 6 · three-year plan
def p_plan(d):
    st.header("6 · The three-year plan: P&L and cash")
    howto("build profit and cash year by year from customers, marketing and fixed costs.",
          "the TADKA margin in tab 9 is an assumption; this tab checks whether the business can actually earn it, and how much cash it burns on the way.",
          "the cash trough (the real funding need) and the year-3 EBITDA margin.")
    concept_notes([C["plan"]])
    if is_lender():
        a, b, c3, e = st.columns(4)
        gb = a.slider("Loan book growth a year", 0.0, 1.0, 0.40, 0.05, key="pl_gb")
        yld = b.slider("Interest yield", 0.10, 0.36, 0.22, 0.01, key="pl_y")
        cof = c3.slider("Cost of funds", 0.06, 0.16, 0.11, 0.005, key="pl_cof")
        cl = e.slider("Credit losses (% of book)", 0.0, 0.10, 0.03, 0.005, key="pl_cl")
        opx = st.slider("Operating costs (% of book)", 0.01, 0.08, 0.03, 0.005, key="pl_opx")
        book = CO["book_now"] * (1 + gb) ** np.arange(0, 4); avg = (book[1:] + book[:-1]) / 2
        _, c, _ = churn(); stores = book * 1e7 / CO["avg_loan"]; adds = np.maximum(stores[1:] - stores[:-1] * (1 - c), 0); mkt = adds * blended_cac() / 1e7
        pat = (avg * (yld - cof - cl - opx) - mkt) * 0.75
        eq = book / (1 + CO["own_de"]); need = eq[1:] - eq[:-1] - np.maximum(pat, 0)
        df = pd.DataFrame({"Year": [1, 2, 3], "Loan book": book[1:], "Net interest income": avg * (yld - cof), "Credit losses": -avg * cl, "Operating costs": -avg * opx,
                           "Marketing": -mkt, "Profit after tax": pat, "ROE": pat / ((eq[1:] + eq[:-1]) / 2), "Outside equity needed": need})
        st.dataframe(df.style.format({c_: "{:.2f}" for c_ in df.columns if c_ not in ("Year", "ROE")} | {"ROE": "{:.1%}"}), hide_index=True, width="stretch")
        tot = need.sum()
        note(f"Over three years the book needs **{cr(tot, 1)}** of outside equity, against today's ask of **{cr(d['ask'], 1)}**. Profit retained covers the rest.")
        record("plan_need", "2 · Is the ask sensible?", "Outside equity needed over 3 years (₹ cr)", tot); record("plan_roe", "3 · What is it worth?", "Year-3 ROE from the plan", float(df["ROE"].iloc[2]), "pct")
    else:
        EX()["fg"] = st.slider("Fixed costs grow each year by", 0.0, 0.80, float(EX().get("fg", 0.25)), 0.05, key="pl_fg")
        st.caption(f"Revenue path: {'adoption model' if st.session_state.get('rev_src', '').startswith('Adoption') else 'founders’ projection'} (switch it in tab 9). CAC and churn come from tabs 2 and 3.")
        p = plan_numbers(d)
        predict("trough", "How much cash in total does the plan burn before it turns positive (₹ cr)?", "₹ cr", -min(np.cumsum(p["cf"]).min(), 0), "cr")
        df = pd.DataFrame({"": ["Revenue", "Contribution", "Fixed costs", "Marketing (new customers × CAC)", "EBITDA", "Tax", "Capex and working capital", "Cash flow", "Cash at year end"],
                           **{f"Year {t}": [p["rev"][i], p["contrib"][i], -p["fixed"][i], -p["mkt"][i], p["ebitda"][i], -p["tax"][i] + 0.0, -p["rev"][i] * (CO["capex"] + CO["nwc"]), p["cf"][i], p["cum"][i]] for i, t in enumerate(p["t"])}})
        st.dataframe(df.style.format({f"Year {t}": "{:,.2f}" for t in p["t"]}), hide_index=True, width="stretch")
        f = fig_base(320)
        f.add_bar(x=[f"Year {t}" for t in p["t"]], y=p["ebitda"], name="EBITDA", marker_color=[GRN if v >= 0 else RED for v in p["ebitda"]])
        f.add_scatter(x=["Today"] + [f"Year {t}" for t in p["t"]], y=[p["cash0"]] + list(p["cum"]), name="Cash in the bank", line=dict(color=NAVY, width=3), mode="lines+markers")
        f.add_hline(y=0, line_color=GREY); f.update_layout(title="EBITDA and cash, ₹ crore (cash includes today's ask)"); st.plotly_chart(f, width="stretch")
        k = st.columns(3)
        k[0].metric("Extra money needed beyond the ask", cr(p["need"], 1))
        k[1].metric("Year-3 EBITDA margin (bottom-up)", pct(p["margin3"]))
        k[2].metric("Margin assumed in TADKA (EBIT + depreciation)", pct(CO["ebit"] + CO["dep"]))
        if p["need"] > 0: note(f"The ask of {cr(d['ask'], 1)} runs out: the plan needs another **{cr(p['need'], 1)}**. Either the founders raise again soon, or the plan is too aggressive.", "warn")
        if p["margin3"] < CO["ebit"] + CO["dep"] - 0.05: note("The bottom-up margin is well below the TADKA margin: the DCF in tab 11 is probably too high.", "warn")
        record("plan_need", "2 · Is the ask sensible?", "Extra money needed beyond the ask (₹ cr)", p["need"]); record("plan_m3", "3 · What is it worth?", "Year-3 EBITDA margin (bottom-up)", p["margin3"], "pct")
        source_box("plan_need")
    disconfirm("Which single line (CAC, churn or fixed-cost growth) would turn the trough positive? Is that change realistic?")
    st.text_area("Your judgement: is the founders' plan fundable as written? What would you change?", key="j_plan", height=80)
    nextstep("**7 · Runway, ask and dilution**.")


# ------------------------------------------------------------------ 8 · term sheet
def p_term(d):
    st.header("8 · The term sheet: the fine print behind the share")
    howto("see how the ESOP pool, a down round and vesting change what the founders really own.",
          "two offers at the same headline valuation can leave founders with very different stakes.",
          "founders' stake after the pool and after a down round.")
    concept_notes([C["esop"], C["anti"], C["term"]])
    s, pre, ask = d["share"], CO["pre"], d["ask"]
    st.subheader("1. The ESOP pool")
    a, b = st.columns(2)
    pool = a.slider("ESOP pool (% of shares after the round)", 0.0, 0.20, 0.10, 0.01, key="ts_pool")
    shuffle = b.toggle("Pool created before the investment (comes out of pre-money)", value=True, key="ts_shuf")
    f_with = 1 - s - pool if shuffle else (1 - s) * (1 - pool)
    eff = pre - pool * d["post"] if shuffle else pre
    predict("fpool", f"With a {pool * 100:.0f}% pool, what share do the founders keep after this round?", "%", f_with * 100, "num")
    k = st.columns(3)
    k[0].metric("Headline pre-money", cr(pre, 1)); k[1].metric("Effective pre-money for founders", cr(eff, 1)); k[2].metric("Founders after the round", pct(f_with))
    f = fig_base(260)
    for lab, val, col in [("Founders", f_with, NAVY), ("ESOP pool", pool, ORG), ("New investor", s, TEAL)]:
        f.add_bar(y=["Cap table"], x=[val * 100], name=lab, orientation="h", marker_color=col, text=[f"{lab} {val * 100:.1f}%"], textposition="inside")
    f.update_layout(barmode="stack", xaxis_title="% of shares", showlegend=False); st.plotly_chart(f, width="stretch")
    record("fpool", "2 · Is the ask sensible?", "Founders after the round, with the ESOP pool", f_with, "pct"); record("effpre", "2 · Is the ask sensible?", "Effective pre-money after the pool (₹ cr)", eff)
    st.subheader("2. A down round and anti-dilution")
    a, b = st.columns(2)
    drop = a.slider("Next round's price is lower by", 0.0, 0.8, 0.40, 0.05, key="ts_drop")
    m2 = b.number_input("New money raised in that round (₹ cr)", value=float(round(ask, 2)), step=0.5, key="ts_m2")
    Sf = 1_000_000; T = Sf / f_with; I1 = s * T; P1 = ask / I1; P2 = P1 * (1 - drop); Cn = m2 / P2
    out = []
    for lab, I in [("No protection", I1), ("Broad-based weighted average", ask / (P1 * (T + m2 / P1) / (T + Cn))), ("Full ratchet", ask / P2)]:
        tot = T + Cn + (I - I1); out.append((lab, Sf / tot, I / tot))
    dfa = pd.DataFrame(out, columns=["Protection", "Founders after the down round", "First investor after the down round"])
    st.dataframe(dfa.style.format({"Founders after the down round": "{:.1%}", "First investor after the down round": "{:.1%}"}), hide_index=True, width="stretch")
    record("fratchet", "2 · Is the ask sensible?", "Founders after a down round, full ratchet", out[2][1], "pct")
    st.subheader("3. Vesting")
    mth = st.slider("A co-founder leaves after (months)", 0, 60, 18, key="ts_vest")
    vest = 0 if mth < 12 else min(mth / 48, 1)
    st.write(f"With 4-year vesting and a 1-year cliff, a co-founder leaving at **{mth} months** keeps **{vest * 100:.0f}%** of their shares; the rest returns to the company for a replacement.")
    note("Liquidation preference is in tab 7 (open its expander). Together with the pool and anti-dilution, it decides who gets paid in a small exit.", "ok")
    disconfirm("Would you sign full ratchet to get a higher headline valuation? What would have to be true about the next round?")
    st.text_area("Your judgement: which term would you negotiate hardest, as founder and as investor?", key="j_term", height=80)
    nextstep("**9 · Free cash flow (TADKA)**.")


# ------------------------------------------------------------------ 12 · exit routes
def p_exit(d):
    st.header("12 · Exit routes: how does the investor get paid?")
    howto("set the likely exits, their chances, timing and value, then see the investor's expected multiple.",
          "a valuation only matters if there is a way out; VCs need a few big exits to cover many small ones.",
          "expected multiple and the share of outcomes that beat the investor's target.")
    concept_notes([C["exit"]])
    ex_v, post = d["exit"], d["post"]
    default = [{"Route": "IPO", "Probability": 0.10, "Years to exit": 7, "Exit value (₹ cr)": round(2 * ex_v, 1)},
               {"Route": "Sale to a strategic buyer", "Probability": 0.30, "Years to exit": 5, "Exit value (₹ cr)": round(ex_v, 1)},
               {"Route": "Secondary sale to a later fund", "Probability": 0.20, "Years to exit": 4, "Exit value (₹ cr)": round(2 * post, 1)},
               {"Route": "Fire sale or acqui-hire", "Probability": 0.40, "Years to exit": 3, "Exit value (₹ cr)": round(0.3 * post, 1)}]
    df = table("exit", default, num_rows="dynamic")
    se = d["share"] * 0.64
    st.caption(f"The investor's {pct(d['share'])} falls to about {pct(se)} after two more 20% rounds. 1× non-participating preference: the investor takes the larger of its money back or its share. Later investors' preferences are ignored here.")
    res = []
    for _, r in df.iterrows():
        v = float(r["Exit value (₹ cr)"]); pref = min(d["ask"], v); conv = se * v
        pay = max(pref, conv); mult = pay / d["ask"] if d["ask"] else float("nan")
        fnd = d["f3"] * v if conv >= pref else d["f3"] / (1 - se) * max(v - pref, 0)
        res.append((r["Route"], float(r["Probability"]), pay, mult, mult ** (1 / max(float(r["Years to exit"]), 0.5)) - 1, fnd))
    R = pd.DataFrame(res, columns=["Route", "Probability", "Investor gets (₹ cr)", "Multiple", "IRR", "Founders get (₹ cr)"])
    ps = R["Probability"].sum()
    if abs(ps - 1) > 0.01: note(f"Probabilities add to {ps:.2f}; they are rescaled to 1.", "warn")
    w = R["Probability"] / ps if ps else R["Probability"]
    em = float((w * R["Multiple"]).sum()); hit = float(w[R["Multiple"] >= CO["roi"]].sum())
    predict("emult", "Weighting every route by its chance, what multiple does the investor expect?", "×", em, "x")
    st.dataframe(R.style.format({"Probability": "{:.0%}", "Investor gets (₹ cr)": "{:.2f}", "Multiple": "{:.2f}×", "IRR": "{:.0%}", "Founders get (₹ cr)": "{:.2f}"}), hide_index=True, width="stretch")
    f = fig_base(320)
    f.add_bar(x=R["Route"], y=R["Multiple"], marker_color=[GRN if m >= CO["roi"] else GREY for m in R["Multiple"]], text=[f"{m:.1f}×" for m in R["Multiple"]], textposition="outside", showlegend=False)
    f.add_hline(y=CO["roi"], line_color=RED, line_dash="dash", annotation_text=f"Investor's target {CO['roi']:.0f}×")
    f.add_hline(y=em, line_color=NAVY, annotation_text=f"Expected {em:.2f}×")
    f.update_layout(title="Investor's multiple by exit route", yaxis_title="× money invested"); st.plotly_chart(f, width="stretch")
    k = st.columns(2)
    k[0].metric("Expected multiple", f"{em:.2f}×", delta="below target" if em < CO["roi"] else "meets target", delta_color="inverse" if em < CO["roi"] else "normal")
    k[1].metric(f"Chance of beating {CO['roi']:.0f}×", pct(hit))
    record("emult", "6 · Put it together", "Investor's expected multiple across exit routes", em, "x"); record("ehit", "6 · Put it together", "Chance of beating the target multiple", hit, "pct")
    source_box("emult")
    disconfirm("Who are the three most likely buyers of this company? Would any regulator stop that sale?")
    st.text_area("Your judgement: which exit is realistic, and does the deal still make sense without the IPO?", key="j_exit", height=80)
    nextstep("**13 · Risk**: turn your ranges into a spread of values.")


# ------------------------------------------------------------------ 15 · fraud and cyber
REG_RISKS = {
    "payments": [("Merchant collusion and fake transactions", 4, 3), ("Mule accounts receiving fraud money", 4, 4), ("QR code swapped or soundbox tampered", 3, 2),
                 ("Merchant app account takeover", 3, 3), ("Breach of merchant KYC data", 2, 5), ("Partner bank outage", 3, 4)],
    "lending": [("Fake or borrowed identities", 3, 4), ("Ghost stores colluding with distributors", 3, 4), ("Borrowers taking loans from many lenders", 4, 3),
                ("Recovery-agent misconduct", 3, 5), ("Breach of borrower data", 2, 5), ("Credit model fails after a shock", 3, 4)],
    "robo": [("Account takeover and redemption to a new bank account", 3, 5), ("SIM-swap or OTP phishing of customers", 4, 3), ("Mis-selling complaints", 3, 3),
             ("Rebalancing algorithm error", 2, 4), ("Breach of PAN and holdings data", 2, 5), ("Exchange or registrar outage", 2, 3)],
    "insurance": [("Fake claims", 4, 3), ("Covers sold without clear consent, refunded later", 4, 3), ("Checkout partner's systems go down", 3, 4),
                  ("Breach of travel or health data", 2, 5), ("Insider leaking customer leads", 2, 4), ("Fraudsters impersonating the agent", 3, 3)],
}


def p_fraud(d):
    st.header("15 · Fraud and cyber risk")
    howto("build a risk register, choose controls, and price the expected loss.",
          "in fintech, fraud is a cost line; one breach can also end the licence.",
          "the top residual risk and the expected annual loss.")
    concept_notes([C["fraud"]])
    g = G(); kind = g["kind"] if st.session_state.name in GTM else {"Payments": "payments", "Lending (NBFC)": "lending", "Robo-advice": "robo", "Embedded insurance": "insurance"}.get(CO["model"], "payments")
    default = [{"Risk": r, "Likelihood (1–5)": l, "Impact (1–5)": i, "Control in place": False, "Control": "", "Owner": ""} for r, l, i in REG_RISKS[kind]]
    df = table("fraud", default, num_rows="dynamic", column_config={"Likelihood (1–5)": st.column_config.NumberColumn(min_value=1, max_value=5, step=1),
                                                                     "Impact (1–5)": st.column_config.NumberColumn(min_value=1, max_value=5, step=1)})
    df = df.dropna(subset=["Risk"])
    L = df["Likelihood (1–5)"].astype(float); I = df["Impact (1–5)"].astype(float); ctl = df["Control in place"].fillna(False).astype(bool)
    Lr = np.where(ctl, np.maximum(L - 2, 1), L); score = Lr * I
    f = fig_base(420)
    for x0, x1, y0, y1, col in [(0.5, 5.5, 0.5, 5.5, "#E8F5EC")]: f.add_shape(type="rect", x0=x0, x1=x1, y0=y0, y1=y1, fillcolor=col, line_width=0, layer="below")
    f.add_shape(type="rect", x0=2.5, x1=5.5, y0=2.5, y1=5.5, fillcolor="#FFF2B3", line_width=0, layer="below")
    f.add_shape(type="rect", x0=3.5, x1=5.5, y0=3.5, y1=5.5, fillcolor="#F8D7DA", line_width=0, layer="below")
    xs, ys, seen = [], [], {}
    for x_, y_ in zip(I, Lr):
        n_ = seen.get((x_, y_), 0); seen[(x_, y_)] = n_ + 1; xs.append(x_ + 0.18 * n_ - 0.09 * (n_ > 0)); ys.append(y_)
    f.add_scatter(x=xs, y=ys, mode="markers+text", text=[str(i + 1) for i in range(len(df))], textposition="middle center", textfont=dict(color="white", size=14),
                  marker=dict(size=30, color=[RED if s_ >= 12 else NAVY for s_ in score]), hovertext=list(df["Risk"]), hoverinfo="text", showlegend=False)
    f.update_layout(title="Risk map after controls (controls lower likelihood by 2)", xaxis=dict(title="Impact", range=[0.5, 5.5], dtick=1), yaxis=dict(title="Likelihood", range=[0.5, 5.5], dtick=1))
    st.plotly_chart(f, width="stretch")
    st.markdown("  ·  ".join(f"**{i + 1}** {r_} (score {sc_:.0f})" for i, (r_, sc_) in enumerate(zip(df["Risk"], score))))
    top = df["Risk"].iloc[int(np.argmax(score))] if len(df) else "–"
    note(f"Top residual risk: **{top}** (score {score.max():.0f} of 25). Who owns it, and what is the control?", "warn" if score.max() >= 12 else "ok")
    st.subheader("Expected fraud loss")
    a, b = st.columns(2)
    vol = a.number_input(g["vol_label"], value=float(EX().get("fr_vol", g["vol"])), step=1.0, key="fr_vol"); EX()["fr_vol"] = vol
    lr = b.number_input("Loss rate the startup bears (%)", value=float(EX().get("fr_lr", g["loss"])), step=0.01, format="%.3f", key="fr_lr"); EX()["fr_lr"] = lr
    el = vol * lr / 100
    base = CO["cur"] if is_lender() else d["contrib"] * 12 / 100
    predict("floss", "What is the expected fraud loss a year (₹ cr)?", "₹ cr", el, "cr")
    st.metric("Expected fraud loss a year", cr(el), delta=f"{el / base * 100:.0f}% of {'profit' if is_lender() else 'annual contribution'}" if base > 0 else None, delta_color="inverse")
    st.subheader("A cyber incident scenario")
    a, b, c3 = st.columns(3)
    pin = a.slider("Chance of a serious breach in a year", 0.0, 0.5, 0.10, 0.01, key="fr_p")
    pen = b.number_input("Penalty and compensation (₹ cr)", value=5.0, step=1.0, key="fr_pen", help="The DPDP Act, 2023 allows up to ₹250 crore for failing to take reasonable security safeguards.")
    lost = c3.slider("Customers who leave after it", 0.0, 0.5, 0.15, 0.05, key="fr_lost")
    cyb = pin * (pen + lost * (CO["cur"] if CO["cur"] else 0))
    st.write(f"Expected cost a year: **{cr(cyb)}** ({pin * 100:.0f}% × (₹{pen:.0f} cr + {lost * 100:.0f}% of today's {CO['metric'].lower()})). Add this to the burn or to the discount rate.")
    record("floss", "4 · How wide is the range?", "Expected fraud loss a year (₹ cr)", el); record("toprisk", "4 · How wide is the range?", "Top residual fraud or cyber risk", top, "txt")
    source_box("floss")
    note("RBI rules limit a customer's liability for unauthorised electronic transactions reported within three working days; the loss then sits with the bank and, through contracts, often with the fintech partner.", "ok")
    disconfirm("If your partner bank's contract moved all fraud losses to you, would the unit economics in tab 1 still work?")
    st.text_area("Your judgement: which control would you fund first, and what does it cost?", key="j_fraud", height=80)
    nextstep("**16 · Ethics and data use**.")


# ------------------------------------------------------------------ 16 · ethics
ETH = [
    ("Consent for data reuse", "TapRupee", "Merchants' payment data could power loan offers from lending partners.",
     [("Share it with lenders automatically", 2, -2, -2), ("Ask each merchant's consent through the Account Aggregator network", 0, 2, 2), ("Share only anonymised totals", 1, 1, 1)]),
    ("Alternative data in credit", "KiranaCredit", "The app could read the borrower's contacts and SMS to score credit.",
     [("Read contacts and SMS for a better score", 1, -2, -2), ("Use only GST and UPI flows the borrower consents to share", 0, 1, 2), ("Use location once at onboarding, with consent", 0, 0, 1)]),
    ("A fair credit model", "KiranaCredit", "At the same sales, the model approves fewer women-owned stores.",
     [("Keep it: the model is accurate overall", 1, -2, -1), ("Test for bias and fix it, even at some accuracy cost", -1, 2, 1), ("Remove gender but keep everything else", 0, -1, 0)]),
    ("Conflict of interest", "NiveshBot", "An in-house fund would pay 1% a year; direct plans pay nothing.",
     [("Steer customers to the in-house fund quietly", 2, -2, -2), ("Disclose the fee and let customers choose", 1, 0, 1), ("Advise direct plans only and charge a clear advisory fee", -1, 2, 2)]),
    ("Checkout design", "SurakshaNow", "A pre-ticked insurance box would triple sales.",
     [("Pre-tick the box", 2, -2, -2), ("Opt-in, with a one-line benefit", 0, 1, 1), ("Opt-in, and highlight the free-look cancellation", -1, 2, 2)]),
    ("Collections", "KiranaCredit", "A store owner is 60 days late after a family emergency.",
     [("Daily calls, including to relatives", 1, -2, -2), ("A reminder and a restructuring offer", 0, 1, 1), ("Pause collection for documented hardship", -1, 2, 1)]),
]


def p_ethics(d):
    st.header("16 · Ethics and data use")
    howto("make six product decisions where revenue, trust and regulation pull in different directions.",
          "these choices decide whether customers, partners and regulators keep trusting the startup.",
          "your choices, your scores, and the line your startup will not cross.")
    concept_notes([C["ethics"]])
    ch = EX().setdefault("eth", {}); tot = np.zeros(3)
    for i, (t, who, sit, opts) in enumerate(ETH):
        with st.container(border=True):
            st.markdown(f"**{i + 1}. {t}**" + (" · ⭐ most relevant to your startup" if who == st.session_state.name else f" · *(a {who}-style dilemma)*"))
            st.write(sit)
            labels = [o[0] for o in opts]
            pick = st.radio("Your choice", labels, index=labels.index(ch[t]) if t in ch else None, key=f"eth_{i}")
            if pick:
                ch[t] = pick; o = opts[labels.index(pick)]; tot += np.array(o[1:])
                st.caption(f"Revenue {o[1]:+d} · Trust {o[2]:+d} · Regulatory safety {o[3]:+d}")
    if ch:
        f = fig_base(300)
        f.add_bar(x=["Revenue", "Trust", "Regulatory safety"], y=tot, marker_color=[ORG, NAVY, GRN], text=[f"{v:+.0f}" for v in tot], textposition="outside", showlegend=False)
        f.update_layout(title=f"Your {len(ch)} choices, added up"); st.plotly_chart(f, width="stretch")
        if tot[0] > 0 and tot[1] < 0: note("You are buying revenue with trust. Which of these would you defend on the front page of a newspaper?", "warn")
        record("ethics", "7 · Decide", "Ethics choices: revenue, trust, regulatory safety", f"{tot[0]:+.0f} / {tot[1]:+.0f} / {tot[2]:+.0f}", "txt")
    note("RBI's digital lending rules restrict lending apps from reading contacts and call logs and limit when recovery agents may call; the 2023 consumer-protection guidelines on dark patterns cover tricks such as sneaking items into a basket.", "ok")
    line = st.text_input("The line our startup will not cross (one sentence)", value=EX().get("eth_line", ""), key="eth_line_in"); EX()["eth_line"] = line
    if line: record("ethline", "7 · Decide", "The line we will not cross", line, "txt")
    disconfirm("Which of your 'ethical' choices would a competitor exploit, and would you still hold the line?")
    nextstep("**17 · Ecosystem and competition**.")


# ------------------------------------------------------------------ 19 · team and governance
GOV = ["Founders know this market first-hand", "Skills complement each other (tech, risk, sales)", "Clean cap table, no early dead equity",
       "Board has an independent director", "Accounts audited, financial controls in place", "Compliance and grievance officer appointed",
       "Related-party dealings disclosed", "No single person holds all keys (bank, code, data)"]
FLAGS = ["A founder's relative is a key vendor", "No audited accounts for two years", "CFO changed twice in a year", "Regulator's earlier notice not disclosed"]


def p_gov(d):
    st.header("19 · Team and governance")
    howto("score the team and its controls, and see how governance changes the discount rate and the value.",
          "investors back people, and weak governance is the usual reason good businesses lose investors' money.",
          "governance score, the premium on the discount rate, and the value after it.")
    concept_notes([C["gov"]])
    gv = EX().setdefault("gov", {})
    cols = st.columns(2); sc = []
    for i, q in enumerate(GOV):
        with cols[i % 2]:
            v = st.slider(q, 1, 5, int(gv.get(q, 3)), key=f"gov_{i}"); gv[q] = v; sc.append(v)
    st.markdown("**Red flags found in due diligence**")
    fl = [st.checkbox(x, value=gv.get("f_" + x, False), key=f"gfl_{i}") for i, x in enumerate(FLAGS)]
    for x, v in zip(FLAGS, fl): gv["f_" + x] = v
    s = (np.mean(sc) - 1) / 4; prem = min((1 - s) * 6 + 2 * sum(fl), 12) / 100
    base = d["dcf_fn"](CO["rate"]); adj = d["dcf_fn"](CO["rate"] + prem)
    predict("govdcf", f"If governance adds {prem * 100:.1f} points to the discount rate, what is the DCF value (₹ cr)?", "₹ cr", adj, "cr")
    k = st.columns(3)
    k[0].metric("Governance score", f"{s * 100:.0f} / 100")
    k[1].metric("Premium on the discount rate", f"+{prem * 100:.1f} points")
    k[2].metric("DCF value after the premium", cr(adj, 1), delta=f"{(adj / base - 1) * 100:.0f}% vs {cr(base, 1)}" if base else None, delta_color="inverse")
    if any(fl): note("Any red flag usually means the investor asks for it to be fixed before signing (a condition precedent), not just a higher rate.", "warn")
    record("gov", "5 · Is the multiple real?", "Governance score (of 100)", s * 100, "num"); record("govprem", "5 · Is the multiple real?", "Governance premium on the discount rate", prem, "pct")
    source_box("gov")
    disconfirm("Which of these scores did you take on the founders' word? How would you check it in due diligence?")
    st.text_area("Your judgement: one governance condition you would write into the term sheet.", key="j_gov", height=80)
    nextstep("**20 · Ant Financial lens**.")

# ------------------------------------------------------------------ 14 · decision
def p_decide(d):
    st.header("22 · Decision: the football field and your memo")
    howto("see every method's range on one chart, then decide amount, price and conditions, and defend them.",
          "this is what the Investment Committee and the Regulator Panel will vote on.",
          "your decision, your confidence, and a three-sentence justification with at least two numbers.")
    concept_notes([C["ff"]])
    sv = st.session_state.get("score_val", None)
    bars = [("Multiples", d["mlo"], d["mhi"]), ("VC method (10× to the investor's multiple)", d["pre10"], d["pre3"]),
            ("DCF (rate ± 5 points)", d["dcf_lo"], d["dcf_hi"]), ("Monte Carlo (P10 to P90)", d["p10"], d["p90"])]
    if sv: bars.append(("Scorecard (± 10%)", sv * 0.9, sv * 1.1))
    f = fig_base(380)
    for i, (n, lo, hi) in enumerate(bars):
        lo, hi = max(min(lo, hi), 0), max(max(lo, hi), 0)
        f.add_bar(y=[n], x=[hi - lo], base=[lo], orientation="h", marker_color=[NAVY, ORG, TEAL, PUR, GRN][i], text=[f"{lo:.1f} – {hi:.1f}"], textposition="inside", showlegend=False)
    f.add_vline(x=CO["pre"], line_color=RED, line_width=3, annotation_text=f"Pre-money asked ₹{CO['pre']:.0f} cr", annotation_font_color=RED)
    gut = st.session_state.decision.get("gut")
    if gut: f.add_vline(x=gut["val"], line_color=GREY, line_dash="dash", annotation_text="Your gut call", annotation_position="bottom right")
    f.update_layout(title="Pre-money by method (₹ crore)", xaxis_title="₹ crore"); st.plotly_chart(f, width="stretch")
    lo = min(max(min(b[1], b[2]), 0) for b in bars); hi = max(max(b[1], b[2]) for b in bars)
    where = "below" if CO["pre"] < lo else ("above" if CO["pre"] > hi else "inside")
    note(f"The ask of **{cr(CO['pre'], 1)}** sits **{where}** the range {cr(lo, 1)} – {cr(hi, 1)}.")
    record("ff", "6 · Put it together", "Lowest – highest value across methods (₹ cr)", f"{lo:.1f} – {hi:.1f}", "txt")
    v = st.session_state.reg.get("verdict", "not set")
    if v == "Red flag": note("The Regulator Panel verdict is **Red flag**: you may not invest until it is cleared.", "warn")
    st.subheader("Your decision")
    D = st.session_state.decision
    a, b, c3 = st.columns(3)
    inv = a.radio("Invest?", ["Yes", "No"], index=0 if D.get("inv", "Yes") == "Yes" else 1, key="d_inv")
    amt = b.number_input("Amount (₹ cr)", value=float(D.get("amt", round(d["ask"], 2))), step=0.25, key="d_amt")
    pre = c3.number_input("Pre-money you'd accept (₹ cr)", value=float(D.get("pre", round(min(max(d["p50"], 0.5), CO["pre"]), 1))), step=0.5, key="d_pre")
    cond = st.text_input("Condition (milestone, partner, board seat, tranche…)", value=D.get("cond", ""), key="d_cond")
    one = st.text_input("The one number that decided it", value=D.get("one", st.session_state.log.get("one", {}).get("value", "")), key="d_one")
    conf = st.slider("How sure are you? (%)", 50, 100, int(D.get("conf", 70)), 5, key="d_conf")
    memo = st.text_area("Justify it in three sentences, using at least two numbers from your passport", value=D.get("memo", ""), key="d_memo", height=110)
    nums = re.findall(r"\d+(?:\.\d+)?", memo)
    if memo and len(nums) < 2: note("Your memo has fewer than two numbers. Investors decide on numbers: add them.", "warn")
    if st.button("✅ Save my decision", type="primary"):
        D.update(inv=inv, amt=amt, pre=pre, cond=cond, one=one, conf=conf, memo=memo)
        share = amt / (pre + amt) if inv == "Yes" and pre + amt > 0 else 0
        record("decision", "7 · Decide", "Decision", f"{inv}: ₹{amt:.2f} cr at ₹{pre:.1f} cr pre-money ({share * 100:.1f}%), condition: {cond or 'none'}", "txt")
        record("onenum", "7 · Decide", "The one number", one, "txt")
        st.success("Saved to your passport.")
    if gut and D.get("memo"):
        st.subheader("🪞 Gut call vs analysis")
        st.write(f"Before any analysis you said **{gut['inv']}**, worth **{cr(gut['val'], 1)}**, at {gut['conf']}% confidence. "
                 f"Now you say **{D['inv']}** at **{cr(D['pre'], 1)}**, at {D['conf']}% confidence.")
        gs = st.session_state.guesses
        if gs:
            errs = [abs(g["guess"] - g["actual"]) / max(abs(g["actual"]), 1e-9) for g in gs.values()]
            confs = [g["conf"] for g in gs.values()]
            st.write(f"Across your {len(gs)} predictions, you were on average **{np.mean(errs) * 100:.0f}% away** at an average confidence of **{np.mean(confs):.0f}%**. "
                     + ("Your confidence ran ahead of your accuracy: that's over-confidence." if np.mean(errs) > 0.25 and np.mean(confs) > 70 else "Your confidence roughly matched your accuracy."))
    nextstep("**23 · Passport and report**: download your evidence for the appendix slide.")


# ------------------------------------------------------------------ 15 · passport
def p_pass(d):
    st.header("23 · Valuation passport and report")
    howto("check every number you recorded, add missing sources, and download your passport.",
          "the passport is your appendix slide and your evidence in the number audit.",
          "nothing new: complete the amber rows.")
    log = st.session_state.log
    if not log:
        st.info("Nothing recorded yet. Work through the tabs: each one writes its key numbers here."); return
    order = ["1 · Facts", "2 · Is the ask sensible?", "3 · What is it worth?", "4 · How wide is the range?", "5 · Is the multiple real?", "6 · Put it together", "7 · Decide"]
    rows = sorted(log.items(), key=lambda kv: (order.index(kv[1]["step"]) if kv[1]["step"] in order else 9))
    df = pd.DataFrame([(v["step"], v["label"], fmtv(v["value"], v["fmt"]), v.get("source", ""), v.get("why", "")) for k, v in rows],
                      columns=["Step", "Number", "Value", "Source", "Reason"])
    def amber(r): return ["background-color:#FFF2B3" if (r["Source"] == "" and r["Step"] not in ("7 · Decide", "6 · Put it together")) else "" for _ in r]
    st.dataframe(df.style.apply(amber, axis=1), hide_index=True, width="stretch", height=min(640, 38 * (len(df) + 1)))
    miss = sum(1 for k, v in rows if not v.get("source") and v["step"] not in ("7 · Decide", "6 · Put it together"))
    if miss: note(f"**{miss}** numbers have no source yet (amber). Go back to those tabs and fill in 'Where does this number come from?'.", "warn")
    else: note("Every number has a source. Your passport is ready for the appendix slide.", "ok")
    head = pd.DataFrame([("Team", st.session_state.team), ("Startup", st.session_state.name), ("Role", st.session_state.role)], columns=["", ""])
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        head.to_excel(w, sheet_name="Passport", index=False, header=False)
        df.to_excel(w, sheet_name="Passport", index=False, startrow=4)
        if st.session_state.shocks: pd.DataFrame(st.session_state.shocks).to_excel(w, sheet_name="Shocks", index=False)
        if st.session_state.guesses: pd.DataFrame([dict(question=g["q"], guess=g["guess"], model=g["actual"], confidence=g["conf"]) for g in st.session_state.guesses.values()]).to_excel(w, sheet_name="Predictions", index=False)
    a, b = st.columns(2)
    a.download_button("⬇️ Download passport (Excel)", buf.getvalue(), file_name=f"Passport_{st.session_state.name}_{st.session_state.team or 'team'}.xlsx")
    md = f"# Valuation passport: {st.session_state.name}\nTeam: {st.session_state.team} · Role: {st.session_state.role}\n\n| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n"
    md += "\n".join("| " + " | ".join(str(x) for x in r) + " |" for r in df.itertuples(index=False))
    b.download_button("⬇️ Download as text (for slides)", md, file_name=f"Passport_{st.session_state.name}.md")
    st.subheader("🪞 Reflection card (copy these into the peer-review form)")
    D, gut, gs = st.session_state.decision, st.session_state.decision.get("gut"), st.session_state.guesses
    errs = [abs(g["guess"] - g["actual"]) / max(abs(g["actual"]), 1e-9) * 100 for g in gs.values()]
    GUT = {"Yes": "Invest at the price asked", "No": "Do not invest", "Only at a lower price": "Invest only at a lower price"}
    fin = "not saved: tab 22"
    if "inv" in D and "pre" in D:
        fin = "Do not invest" if D["inv"] == "No" else ("Invest only at a lower price" if D["pre"] < CO["pre"] - 1e-9 else "Invest at the price asked")
    card = [("Gut call before any analysis", GUT.get(gut["inv"], gut["inv"]) if gut else "not made: tab 0"),
            ("Gut-call value (₹ crore)", f"{gut['val']:.1f}" if gut else "–"),
            ("Final decision", fin),
            ("Final pre-money you would accept (₹ crore)", f"{D['pre']:.1f}" if "pre" in D else "–"),
            ("Average % away in your predictions", f"{np.mean(errs):.0f}" if errs else "no predictions locked yet"),
            ("Average confidence in your predictions (%)", f"{np.mean([g['conf'] for g in gs.values()]):.0f}" if gs else "–"),
            ("Predictions locked", str(len(gs)))]
    st.table(pd.DataFrame(card, columns=["Form question", "Your answer"]).set_index("Form question"))
    if errs and np.mean(errs) > 25 and np.mean([g["conf"] for g in gs.values()]) > 70:
        note("Your confidence ran ahead of your accuracy. Say so honestly in the reflection: it is the most useful thing you will learn here.", "warn")
    if PEER_FORM_URL:
        st.link_button("📝 Open the peer-review form", PEER_FORM_URL, type="primary")
    else:
        st.caption("Your instructor will share the peer-review form link.")
    st.caption("Fictional companies and illustrative figures, for education only.")


# ------------------------------------------------------------------ pin board
def p_board(d):
    st.header("📌 Concept pin board")
    st.markdown("Every idea in the studio on one board. Open any note; each has the idea, an analogy, an Indian example, the usual trap and the formula.")
    for k in ["file", "unit", "burn", "gtm", "ret", "tam", "bass", "plan", "dilution", "esop", "anti", "term", "tadka", "dal", "dcf", "vc", "mult", "pb", "score", "exit", "mc", "tornado", "reg", "fraud", "ethics", "net", "void", "stake", "gov", "ff"]:
        c = C[k]
        with st.expander(c["t"]):
            sticky(c["plain"], "yel", big=True)
            cols = st.columns(3)
            with cols[0]: sticky("💡 " + c["analogy"], "pink")
            with cols[1]: sticky("🇮🇳 " + c["india"], "grn")
            with cols[2]: sticky("⚠️ " + c["trap"], "blue")
            for L in c.get("formula", []): st.latex(L)
    st.markdown("<div class='pin-title'>📌 Glossary</div>", unsafe_allow_html=True)
    G = [("ARPU", "Revenue per customer (here, per year)"), ("CAC", "Cost to acquire a customer"), ("LTV", "Lifetime value: contribution over a customer's life"),
         ("Burn", "Cash lost each month"), ("Runway", "Months the cash lasts"), ("Pre-money / post-money", "Value before / after the new money"),
         ("TAM / SAM / SOM", "Total / serviceable / obtainable market"), ("p, q, m (Bass)", "Innovation rate, imitation rate, eventual adopters"),
         ("FCF", "Free cash flow"), ("NOPAT", "EBIT × (1 − tax)"), ("βA, βE", "Asset (business) beta; equity beta"), ("Ke", "Cost of equity"),
         ("TV", "Terminal value"), ("P10 / P90", "One run in ten is below / above"), ("P/B, ROE", "Price-to-book; return on equity"),
         ("FLDG", "First loss default guarantee"), ("MDR", "Merchant discount rate (fee on a payment)"), ("CCPS", "Compulsorily convertible preference shares")]
    gc = st.columns(3)
    for i, (a, b) in enumerate(G):
        with gc[i % 3]: sticky(f"<b>{a}</b><br>{b}", ["yel", "blue", "grn"][i % 3])


# ------------------------------------------------------------------ sidebar and router
PAGES = [("🏁 0 · Start: the role-play", p_start), ("🗂 Company file", p_file),
         ("1 · Business model", p_unit), ("2 · Go-to-market: channels and CAC", p_gtm), ("3 · Retention: the leaky bucket", p_ret),
         ("4 · Market size: TAM, SAM, SOM", p_market), ("5 · Adoption: Bass diffusion", p_bass),
         ("6 · Three-year plan: P&L and cash", p_plan), ("7 · Runway, ask and dilution", p_ask), ("8 · Term sheet", p_term),
         ("9 · Free cash flow (TADKA)", p_tadka), ("10 · Discount rate (dal and tadka)", p_rate), ("11 · Valuation", p_val),
         ("12 · Exit routes", p_exit), ("13 · Risk: Monte Carlo and sensitivity", p_risk),
         ("14 · Regulation", p_reg), ("15 · Fraud and cyber risk", p_fraud), ("16 · Ethics and data use", p_ethics),
         ("17 · Ecosystem and competition", p_eco), ("18 · Stakeholders", p_stake), ("19 · Team and governance", p_gov),
         ("20 · Ant Financial lens", p_ant), ("21 · Shock cards", p_shock),
         ("22 · Decision", p_decide), ("23 · Passport and report", p_pass), ("📌 Concept pin board", p_board)]
NAV = [p for p in PAGES if p[1]]

with st.sidebar:
    st.markdown("### 🚀 FinTech Venture Studio")
    st.markdown(credit_html(), unsafe_allow_html=True)
    choice = st.selectbox("Startup", list(PRESETS) + ["Build your own"], index=(list(PRESETS) + ["Build your own"]).index(st.session_state.name), key="pick")
    if choice != st.session_state.name:
        st.session_state.co = dict(PRESETS[choice]) if choice in PRESETS else dict(CUSTOM)
        st.session_state.name = choice; st.session_state.log = {}; st.session_state.guesses = {}; st.session_state.decision = {}; st.session_state.shocks = []; st.session_state.ex = {}
        for k in [k for k in st.session_state if str(k).startswith(("de_", "eth_", "gov_", "gfl_", "ret_", "fr_", "ts_", "pl_", "gtm_"))]: del st.session_state[k]
        st.rerun()
    if "visited" not in st.session_state: st.session_state.visited = set()
    labels = [p[0] for p in NAV]
    page = st.radio("Go to", labels, key="nav")
    st.session_state.visited.add(page)
    st.progress(len(st.session_state.visited) / len(NAV), text=f"{len(st.session_state.visited)} of {len(NAV)} tabs opened")
    with st.expander("💾 Save or load your work"):
        blob = json.dumps(dict(name=st.session_state.name, co={k: (list(v) if isinstance(v, tuple) else v) for k, v in CO.items()}, log=st.session_state.log,
                               guesses=st.session_state.guesses, decision=st.session_state.decision, shocks=st.session_state.shocks, team=st.session_state.team,
                               role=st.session_state.role, reg=st.session_state.reg, eco=st.session_state.eco, stake=st.session_state.stake, ex=st.session_state.ex), default=str)
        st.download_button("Download my progress", blob, file_name=f"studio_{st.session_state.name}.json")
        up = st.file_uploader("Load a saved file", type="json")
        if up is not None and st.button("Load it"):
            j = json.loads(up.read()); co = j["co"]; co["mc"] = tuple(co["mc"])
            st.session_state.co = co; st.session_state.name = j["name"]
            for k in ["log", "guesses", "decision", "shocks", "team", "role", "reg", "eco", "stake", "ex"]: st.session_state[k] = j.get(k, st.session_state.get(k, {}))
            for k in [k for k in st.session_state.ex if k.endswith("_init")]: del st.session_state.ex[k]
            for k in [k for k in st.session_state if str(k).startswith(("de_", "eth_", "gov_", "gfl_", "ret_", "fr_", "ts_", "pl_", "gtm_"))]: del st.session_state[k]
            st.rerun()
    st.caption("Fictional companies and illustrative figures, for education only.")

CO = st.session_state.co
D0 = compute(CO)
dict(NAV)[page](D0)
st.markdown("<div class='footer'>FinTech Venture Studio · Developed & designed by Prof. Shalini Velappan, IIM Tiruchirappalli · LiFin Lab · For education only: not investment, legal or regulatory advice.</div>", unsafe_allow_html=True)
