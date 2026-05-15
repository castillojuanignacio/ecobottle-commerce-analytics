import pandas as pd

DW = "Data Warehouse/"

def _read(csv_name: str) -> pd.DataFrame:
    return pd.read_csv(f"{DW}{csv_name}.csv")

def build_one_big_table():
    print("→ Construyendo OBT UNIFICADA (ventas + NPS + Web) ...")

    foi = _read("fact_order_item")  
    fo  = _read("fact_order")        
    fp  = _read("fact_payment")      
    fs  = _read("fact_shipment")     
    fn  = _read("fact_nps_response") 
    fw  = _read("fact_web_session")  
    
    dcu = _read("dim_customer")      
    dpr = _read("dim_products")      
    dst = _read("dim_store")         
    dch = _read("dim_channel")       
    dti = _read("dim_time")          
    dad = _read("dim_address")       
    dpm = _read("dim_payment")       

    sales = (
        foi
        .merge(fo.add_suffix("_order"), left_on="order_id", right_on="order_id_order", how="left")
        .merge(fp.add_suffix("_pay"),   left_on="order_id", right_on="order_id_pay",   how="left")
        .merge(fs.add_suffix("_ship"),  left_on="order_id", right_on="order_id_ship",  how="left")
        .merge(dcu, on="customer_key", how="left")
        .merge(dpr, on="product_key",  how="left")
        .merge(dst, on="store_key",    how="left")
        .merge(dch, on="channel_key",  how="left")
        .merge(dti.add_suffix("_oi"),   left_on="time_key",       right_on="time_key_oi",   how="left")
        .merge(dti.add_suffix("_ord"),  left_on="time_key_order", right_on="time_key_ord",  how="left")
        .merge(dti.add_suffix("_pay"),  left_on="time_key_pay",   right_on="time_key_pay",  how="left")
        .merge(dti.add_suffix("_ship"), left_on="time_key_ship",  right_on="time_key_ship", how="left")
        .merge(dad.add_suffix("_shipaddr"),
               left_on="ship_address_key_order", right_on="address_key_shipaddr", how="left")
        .merge(dad.add_suffix("_billaddr"),
               left_on="bill_address_key_order", right_on="address_key_billaddr", how="left")
        .merge(dpm, left_on="payment_key_pay", right_on="payment_key", how="left", suffixes=("", "_pm"))
    )

    sales["date_ord"] = pd.to_datetime(sales.get("date_ord"), errors="coerce")
    sales = sales.dropna(subset=["date_ord"])
    sales["year_join"]  = sales["date_ord"].dt.year
    sales["month_join"] = sales["date_ord"].dt.month

    nps = fn.merge(dti[["time_key", "date"]], on="time_key", how="left")
    nps["date"] = pd.to_datetime(nps["date"], errors="coerce")
    nps = nps.dropna(subset=["date"])
    nps["year"]  = nps["date"].dt.year
    nps["month"] = nps["date"].dt.month

    nps_agg = (
        nps.groupby(["customer_key", "year", "month"], as_index=False)
           .agg(
               nps_responses = ("score", "count"),
               nps_promoters = ("score", lambda s: (s >= 9).sum()),
               nps_passives  = ("score", lambda s: ((s >= 7) & (s <= 8)).sum()),
               nps_detractors= ("score", lambda s: (s <= 6).sum()),
               nps_avg_score = ("score", "mean")
           )
    )
    nps_agg["nps_points"] = ((nps_agg["nps_promoters"] - nps_agg["nps_detractors"]) / nps_agg["nps_responses"]) * 100

    web = fw.merge(dti[["time_key", "date"]], left_on="started_time_key", right_on="time_key", how="left")
    web["date"] = pd.to_datetime(web["date"], errors="coerce")
    web = web.dropna(subset=["date"])
    web["year"]  = web["date"].dt.year
    web["month"] = web["date"].dt.month

    web_agg = (
        web.groupby(["customer_key", "year", "month"], as_index=False)
           .agg(
               web_sessions         = ("session_id", "count"),
               web_duration_seconds = ("duration_seconds", "sum")
           )
    )

    base = (
        sales
        .merge(
            nps_agg, left_on=["customer_key", "year_join", "month_join"],
            right_on=["customer_key", "year", "month"], how="left"
        ).drop(columns=["year", "month"])
        .merge(
            web_agg, left_on=["customer_key", "year_join", "month_join"],
            right_on=["customer_key", "year", "month"], how="left"
        ).drop(columns=["year", "month"])
    )

    for c in [
        "nps_responses","nps_promoters","nps_passives","nps_detractors","nps_avg_score","nps_points",
        "web_sessions","web_duration_seconds"
    ]:
        if c in base.columns:
            base[c] = base[c].fillna(0)

    cols = [
        # Claves/grano
        "order_item_id","order_id","product_key","customer_key","store_key","channel_key",
        "time_key","time_key_order","time_key_pay","time_key_ship",
        # Métricas de línea
        "quantity","unit_price","discount_amount","line_total",
        # Totales de pedido
        "subtotal_order","shipping_fee_order","tax_amount_order","total_amount_order",
        # Pago
        "payment_id_pay","amount_pay","paid_at_pay","transaction_ref_pay","method","status",
        # Envío
        "shipment_id_ship","carrier_ship","status_ship","shipped_at_ship","delivered_at_ship","delivery_days_ship",
        # Producto
        "product_id","sku","product_name","category_id","category_name","list_price","status_x","created_at_x",
        # Cliente
        "customer_id","first_name","last_name","email","status_y","created_at_y",
        # Canal/tienda
        "channel_id","channel_code","channel_name","store_id","store_name",
        # Dirección de envío
        "address_id_shipaddr","line1_shipaddr","city_shipaddr","province_name_shipaddr","postal_code_shipaddr","country_code_shipaddr",
        # Dirección de facturación
        "address_id_billaddr","line1_billaddr","city_billaddr","province_name_billaddr","postal_code_billaddr","country_code_billaddr",
        # Fechas (ítem)
        "date_oi","year_oi","quarter_oi","month_oi","week_oi","day_oi","day_name_oi","is_weekend_oi",
        # Fechas (pedido)
        "date_ord","year_ord","quarter_ord","month_ord","week_ord","day_ord","day_name_ord","is_weekend_ord",
        # Fechas (pago)
        "date_pay","year_pay","quarter_pay","month_pay","week_pay","day_pay","day_name_pay","is_weekend_pay",
        # Fechas (envío)
        "date_ship","year_ship","quarter_ship","month_ship","week_ship","day_ship","day_name_ship","is_weekend_ship",
        # Uniones
        "year_join","month_join",
        # Agregados NPS
        "nps_responses","nps_promoters","nps_passives","nps_detractors","nps_avg_score","nps_points",
        # Agregados WEB
        "web_sessions","web_duration_seconds"
    ]
    cols = [c for c in cols if c in base.columns]
    base = base[cols]

    out_path = f"{DW}one_big_table.csv"
    base.to_csv(out_path, index=False)
    print(f"✅ OBT UNIFICADA → {out_path}")
