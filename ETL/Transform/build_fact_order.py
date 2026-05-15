import pandas as pd
from ETL.Extract.read_raw import read_raw
from ETL.Load.save_dw import save_dw

def build_fact_order():
    orders = read_raw("sales_order.csv", parse_dates=["order_date"])

    dim_customer = pd.read_csv("Data Warehouse/dim_customer.csv")
    dim_store = pd.read_csv("Data Warehouse/dim_store.csv")
    dim_channel = pd.read_csv("Data Warehouse/dim_channel.csv")
    dim_time = pd.read_csv("Data Warehouse/dim_time.csv")
    dim_address = pd.read_csv("Data Warehouse/dim_address.csv")

    orders["date_key"] = orders["order_date"].dt.strftime("%Y%m%d").astype(int)
    orders = orders.merge(dim_time[["time_key", "date_key"]], on="date_key", how="left")

    orders = orders.merge(dim_customer[["customer_key", "customer_id"]], on="customer_id", how="left")
    orders = orders.merge(dim_store[["store_key", "store_id"]], on="store_id", how="left")
    orders = orders.merge(dim_channel[["channel_key", "channel_id"]], on="channel_id", how="left")

    orders = orders.merge(
        dim_address[["address_key", "address_id"]],
        left_on="shipping_address_id",
        right_on="address_id",
        how="left"
    ).rename(columns={"address_key": "ship_address_key"}).drop(columns=["address_id"])

    orders = orders.merge(
        dim_address[["address_key", "address_id"]],
        left_on="billing_address_id",
        right_on="address_id",
        how="left"
    ).rename(columns={"address_key": "bill_address_key"}).drop(columns=["address_id"])

    fact_order = orders[[
        "order_id",
        "time_key",
        "customer_key",
        "store_key",
        "channel_key",
        "ship_address_key",
        "bill_address_key",
        "subtotal",
        "shipping_fee",
        "tax_amount",
        "total_amount"
    ]].copy()

    save_dw(fact_order, "fact_order.csv")
    print("✅ Guardado fact_order.csv en Data Warehouse/")
    return fact_order
