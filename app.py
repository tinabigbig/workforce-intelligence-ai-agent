import streamlit as st
import pandas as pd
import altair as alt
from pathlib import Path
import tempfile
from workforce.data import build_database
from workforce.engine import ask, execute_plan, QueryRejected, ROLES
from workforce.metrics import METRICS

st.set_page_config(page_title="Workforce Intelligence", layout="wide")
st.title("Workforce Intelligence")
st.caption("Independent portfolio demo • synthetic 2025 data • CAD • no employer affiliation")

@st.cache_resource
def database():
    return build_database(Path(tempfile.mkdtemp()) / "workforce.duckdb")

db = database()
role = st.sidebar.selectbox("Simulated role", list(ROLES), index=1)
st.sidebar.warning("Demo role selector is not authentication. Production requires server-side identity and warehouse IAM.")
mode = st.sidebar.radio("Query mode", ["Offline semantic parser", "Gemini (optional)"])
q = st.text_input("Ask a workforce question", "vendor spend by department")
if st.button("Run query"):
    try:
        if mode.startswith("Gemini"):
            from workforce.gemini import gemini_plan
            result = execute_plan(db, gemini_plan(q,role),role)
        else:
            result = ask(db,q,role)
        st.subheader(result["metric"].replace("_"," ").title())
        st.caption(result["definition"] + " | Unit: " + result["unit"])
        frame = pd.DataFrame(result["rows"], columns=result["columns"])
        if len(frame.columns)==1 and not frame.empty:
            value = frame.iloc[0,0]
            st.metric(result["unit"], "No data" if pd.isna(value) else f"{value:,.2f}")
        else:
            st.dataframe(frame, use_container_width=True)
            if not frame.empty:
                st.altair_chart(alt.Chart(frame).mark_bar().encode(
                    x=alt.X(frame.columns[0]+":N", title=frame.columns[0]),
                    y=alt.Y("value:Q", title=result["unit"]),
                    tooltip=list(frame.columns)), use_container_width=True)
        with st.expander("Query evidence"):
            st.code(result["sql"],language="sql")
            st.json(result["parameters"])
    except QueryRejected as exc:
        st.warning(str(exc))
    except Exception:
        st.error("Query could not be completed. Check local dependencies or cloud configuration.")
with st.expander("Metric catalog"):
    st.dataframe(pd.DataFrame([{"metric":k,"definition":v.definition,"unit":v.unit} for k,v in METRICS.items()]))

st.divider()
st.header("Workforce planning")
from workforce.planning import monthly_history, backtest, cost_scenario
history=monthly_history(db,role)
history_frame=pd.DataFrame(history)
st.line_chart(history_frame.set_index("month")["spend"])
st.caption("Monthly spend, CAD, in the selected simulated region scope.")
measure=st.selectbox("Forecast metric",["headcount","spend"])
if len(history)>6:
    report=backtest([r[measure] for r in history])
    st.dataframe(pd.DataFrame([{"method":k,"MAE":v["mae"],"RMSE":v["rmse"],"WAPE":v["wape"],"Next period":v["next_forecast"]} for k,v in report.items()]))
    st.caption("Expanding-window, one-step backtest. Synthetic history only; next-period extrapolation is illustrative.")
st.subheader("Cost sensitivity")
hours=st.slider("Hours reduction (%)",0,30,5)
rate=st.slider("Hourly rate reduction (%)",0,30,3)
transition=st.number_input("Transition cost (CAD)",min_value=0.0,value=10000.0)
scenario=cost_scenario(sum(r["spend"] for r in history),hours/100,rate/100,transition)
st.metric("Illustrative net savings (CAD)",f'{scenario["net_savings"]:,.0f}')
st.caption(scenario["assumption"])
