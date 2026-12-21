"""The PostgreSQL version of the SalesPulse dashboard."""
import pandas as pd
import streamlit as st
from pg_store import connect, SUMMARY, BY_CITY, RECENT

st.set_page_config(page_title="SalesPulse · PostgreSQL")
st.title("SalesPulse")
st.caption("PostgreSQL · Completed sales · Refreshes every two seconds")


def frame(db, query):
    cursor = db.execute(query)
    return pd.DataFrame(cursor.fetchall(), columns=[col.name for col in cursor.description])


@st.fragment(run_every="2s")
def show_sales():
    with connect() as db, db.transaction():
        db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        count, revenue = db.execute(SUMMARY).fetchone()
        cities = frame(db, BY_CITY)
        recent = frame(db, RECENT)
    first, second, third = st.columns(3)
    first.metric("Revenue", f"₹{revenue:,}")
    second.metric("Unique orders", count)
    third.metric("Average order", f"₹{revenue/count:,.2f}" if count else "₹0")
    if not count:
        st.info("Waiting for the first order. Check the worker and simulator logs.")
        return
    st.subheader("Revenue by city")
    st.bar_chart(cities, x="city", y="revenue_inr", color="#087F78", height=260)
    st.subheader("Last 10 sales added")
    st.dataframe(recent, use_container_width=True, hide_index=True)


show_sales()
