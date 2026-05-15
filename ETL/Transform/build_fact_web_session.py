import pandas as pd
from ETL.Extract.read_raw import read_raw
from ETL.Load.save_dw import save_dw

def build_fact_web_session():
    sessions = read_raw("web_session.csv", parse_dates=["started_at", "ended_at"])

    dim_time = pd.read_csv("Data Warehouse/dim_time.csv")
    dim_customer = pd.read_csv("Data Warehouse/dim_customer.csv")
    dim_channel = pd.read_csv("Data Warehouse/dim_channel.csv")

    sessions["started_date_key"] = (
        sessions["started_at"]
        .dt.strftime("%Y%m%d")
        .astype("Int64")  
    )

    sessions["ended_date_key"] = (
        sessions["ended_at"]
        .dt.strftime("%Y%m%d")
        .where(sessions["ended_at"].notna())
        .astype("Int64")  
    )

    sessions = sessions.merge(
        dim_time[["time_key", "date_key"]].rename(columns={"time_key": "started_time_key"}),
        left_on="started_date_key",
        right_on="date_key",
        how="left"
    ).drop(columns=["date_key"])

    sessions = sessions.merge(
        dim_time[["time_key", "date_key"]].rename(columns={"time_key": "ended_time_key"}),
        left_on="ended_date_key",
        right_on="date_key",
        how="left"
    ).drop(columns=["date_key"])

    sessions = sessions.merge(
        dim_customer[["customer_key", "customer_id"]],
        on="customer_id",
        how="left"
    )

    online_key = pd.NA
    try:
        if "channel_code" in dim_channel.columns:
            m = dim_channel.loc[dim_channel["channel_code"].astype(str).str.lower().str.strip() == "online", "channel_key"]
            if not m.empty:
                online_key = int(m.iloc[0])
        if pd.isna(online_key) and "channel_name" in dim_channel.columns:
            m = dim_channel.loc[dim_channel["channel_name"].astype(str).str.lower().str.strip().isin(["online", "tienda online", "web"]), "channel_key"]
            if not m.empty:
                online_key = int(m.iloc[0])
        if pd.isna(online_key) and "channel_id" in dim_channel.columns:
            m = dim_channel.loc[dim_channel["channel_id"] == 1, "channel_key"]
            if not m.empty:
                online_key = int(m.iloc[0])
    except Exception:
        pass

    sessions["channel_key"] = pd.Series([online_key] * len(sessions), dtype="Int64")

    sessions["duration_seconds"] = (
        (sessions["ended_at"] - sessions["started_at"]).dt.total_seconds()
        .astype("Int64")
    )

    fact_web_session = sessions[[
        "session_id",
        "customer_key",
        "started_time_key",
        "ended_time_key",
        "channel_key",
        "source",
        "device",
        "started_at",
        "ended_at",
        "duration_seconds"
    ]].copy()

    for col in ["customer_key", "started_time_key", "ended_time_key", "channel_key", "duration_seconds"]:
        if col in fact_web_session.columns:
            fact_web_session[col] = fact_web_session[col].astype("Int64")

    save_dw(fact_web_session, "fact_web_session.csv")
    print("✅ Guardado fact_web_session.csv en Data Warehouse/")

    return fact_web_session
