import pandas as pd
from ETL.Extract.read_raw import read_raw
from ETL.Load.save_dw import save_dw

def build_fact_payment():
    payment = read_raw("payment.csv", parse_dates=["paid_at"])
    orders  = read_raw("sales_order.csv", parse_dates=["order_date"])

    dim_payment  = pd.read_csv("Data Warehouse/dim_payment.csv")      
    dim_customer = pd.read_csv("Data Warehouse/dim_customer.csv")     
    dim_time     = pd.read_csv("Data Warehouse/dim_time.csv")         

    df = payment.merge(
        orders[["order_id", "customer_id"]],
        on="order_id",
        how="left"
    )

    df["method"] = df["method"].astype(str).str.strip().str.upper()
    df["status"] = df["status"].astype(str).str.strip().str.upper()
    dim_payment["method"] = dim_payment["method"].astype(str).str.strip().str.upper()
    dim_payment["status"] = dim_payment["status"].astype(str).str.strip().str.upper()

    df = df.merge(
        dim_payment[["payment_key", "method", "status"]],
        on=["method", "status"],
        how="left"
    )

    df = df.merge(
        dim_customer[["customer_key", "customer_id"]],
        on="customer_id",
        how="left"
    )

    df["date_key"] = pd.NA
    mask = df["paid_at"].notna()
    df.loc[mask, "date_key"] = df.loc[mask, "paid_at"].dt.strftime("%Y%m%d")
    df["date_key"] = df["date_key"].astype("Int64")

    df = df.merge(
        dim_time[["time_key", "date_key"]],
        on="date_key",
        how="left"
    )

    fact_payment = df[[
        "payment_id",        
        "order_id",
        "customer_key",
        "payment_key",       
        "time_key",          
        "amount",
        "paid_at",
        "transaction_ref"    
    ]].copy()

    save_dw(fact_payment, "fact_payment.csv")
    print("✅ Guardado fact_payment.csv en Data Warehouse/")

    return fact_payment

