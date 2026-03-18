"""
TGSRTC — Day Service Report Transformer
Run with: streamlit run transform_app.py
"""

import os
import io
import re
import pandas as pd
import streamlit as st
from bs4 import BeautifulSoup

# ── Config ─────────────────────────────────────────────────────────────────
st.set_page_config(page_title="TGSRTC Report Transformer", layout="wide")
st.title("TGSRTC — Day Service Report Transformer")

# ── Inbound folder ─────────────────────────────────────────────────────────
INBOUND_FOLDER = r"C:\Users\rohit\Downloads\dynamic_scheduling-master\data\inbound_daily"

# ── Service Master path ────────────────────────────────────────────────────
SERVICE_MASTER_FILE = r"C:\Users\91709\Desktop\DASHBOARD_replace\dynamic_scheduling_master\data\master\service_master.csv"

# ── Depot mapping — hardcoded (incorrect name in report → correct name) ───
DEPOT_LOOKUP = {
    "ACHAMPET":         "ACHAMPET",
    "ADILABAD":         "ADILABAD",
    "ARMOOR":           "ARMOOR",
    "ASIFABAD":         "ASIFABAD",
    "BANDLAGUDA":       "BANDLAGUDA",
    "BANSWADA":         "BANSWADA",
    "BARKATPURA":       "BARKATPURA",
    "BHADRACHALAM":     "BADRACHALAM",
    "BHAINSA":          "BHAINSA",
    "BHEL":             "BHEL",
    "BHUPALPALLY":      "BHUPALAPALLAY",
    "BODHAN":           "BODHAN",
    "CHENGICHERLA":     "CHENGICHERLA",
    "CONTONMENT":       "CONTONMENT",
    "DEVARAKONDA":      "DEVARAKONDA",
    "DILSUKHNAGAR":     "DILSHUKNAGAR",
    "DUBBAKA":          "DUBBAKA",
    "FALAKNUMA":        "FALAKNUMA",
    "FAROOQNAGAR":      "FAROOQNAGAR",
    "G.D.KHANI":        "GODAVARIKHANI",
    "GADWAL":           "GADWAL",
    "GAJWEL PRAGNAPUR": "GWL-PRGPR",
    "HAKIMPET":         "HAKIMPET",
    "HANUMAKONDA":      "HANAMKONDA",
    "HAYATNAGAR-1":     "HAYATHNAGAR-I",
    "HAYATNAGAR-2":     "HAYATHNAGAR-II",
    "HCU DEPOT":        "HCU",
    "HUSNABAD":         "HUSNABAD",
    "HUZURABAD":        "HUZURABAD",
    "HYDERABAD-I":      "HYDERABAD-I",
    "HYDERABAD-II":     "HYDERABAD-II",
    "IBRAHIMPATNAM":    "IBRAHIMPATNAM",
    "JAGTIAL":          "JAGITYAL",
    "JANAGAON":         "JANGAON",
    "JEEDIMATLA":       "JEEDIMETLA",
    "KACHIGUDA":        "KACHEGUDA",
    "KALVAKURTHY":      "KALVAKURTHY",
    "KAMAREDDI":        "KAMAREDDY",
    "KARIMNAGAR-1":     "KARIMNAGAR-I",
    "KARIMNAGAR-2":     "KARIMNAGAR-II",
    "KHAMMAM":          "KHAMMAM",
    "KODAD":            "KODAD",
    "KOLLAPUR":         "KOLLAPUR",
    "KORUTLA":          "KORUTLA",
    "KOSGI":            "KOSGI",
    "KOTHAGUDAM":       "KOTHAGUDEM",
    "KUKATPALLI":       "KUKATPALLY",
    "KUSHAIGUDA":       "KUSHAIGUDA",
    "MADIRA":           "MADHIRA",
    "MAHABOOBABAD":     "MAHABOOBABAD",
    "MAHABOOBNAGAR":    "MAHABOOBNAGAR",
    "MAHESWARAM":       "MAHESWARAM",
    "MANCHIRYAL":       "MANCHERIAL",
    "MANTHANI":         "MANTHANI",
    "MANUGUR":          "MANUGURU",
    "MEDAK":            "MEDAK",
    "MEDCHAL":          "MEDCHAL",
    "MEHDIPATNAM":      "MEHDIPATNAM",
    "METPALLY":         "METPALLY",
    "MIDHANI":          "MIDHANI",
    "MIRYALAGUDA":      "MIRYALAGUDA",
    "MIYAPUR":          "MIYAPUR-I",
    "MIYAPUR-2":        "MIYAPUR-II",
    "MUSHIRABAD-2":     "MUSHIRABAD",
    "NAGARKURNOOL":     "NAGARKURNOOL",
    "NALGONDA":         "NALGONDA",
    "NARASAMPET":       "NARSAMPET",
    "NARAYANKED":       "NARAYANKHEDA",
    "NARAYANPET":       "NARAYANPET",
    "NARKETPALLY":      "NARKATPALLY",
    "NARSAPUR":         "NARSAPUR",
    "NIRMAL":           "NIRMAL",
    "NIZAMABAD-I":      "NIZAMABAD-I",
    "NIZAMABAD-II":     "NIZAMABAD-II",
    "PARIGI":           "PARGI",
    "PARKAL":           "PARKAL",
    "PICKET":           "PICKET",
    "RAJENDERNAGAR":    "RAJENDRANAGAR",
    "RANIGUNJ-I":       "RANIGUNJ-I",
    "SANGAREDDY":       "SANGAREDDY",
    "SATTUPALLI":       "SATTUPALLY",
    "SHADNAGAR":        "SHADNAGAR",
    "SIDDIPET":         "SIDDIPET",
    "SIRCILLA":         "SIRCILLA",
    "SURYAPET":         "SURYAPET",
    "TANDUR":           "TANDUR",
    "THORROORU":        "THORROR",
    "UPPAL":            "UPPAL",
    "UTNOOR":           "UTNOOR",
    "VEMULAWADA":       "VEMULAWADA",
    "VIKARABAD":        "VIKARABAD",
    "WANAPARTHI":       "WANAPARTHI",
    "WARANGAL-I":       "WARANGAL-I",
    "WARANGAL-II":      "WARANGAL-II",
    "YADAGIRIGUTTA":    "YADAGIRIGUTTA",
    "YELLANDU":         "YELLANDU",
    "ZAHIRABAD":        "ZAHIRABAD",
}

# ── Allowed depots — only these will appear in output after depot renaming ─
# Add or remove depot names here (use the corrected canonical names)
ALLOWED_DEPOTS = {
    "ARMOOR", "BANSWADA", "BHUPALAPALLAY", "BODHAN", "CONTONMENT",
    "HAKIMPET", "HANAMKONDA", "HYDERABAD-I", "HYDERABAD-II", "IBRAHIMPATNAM",
    "JANGAON", "KARIMNAGAR-I", "KUKATPALLY", "MAHABOOBABAD", "NARSAMPET",
    "NIZAMABAD-I", "PARKAL", "THORROR", "WARANGAL-I", "WARANGAL-II",
}
# ══════════════════════════════════════════════════════════════════════════

def apply_depot_lookup(series: pd.Series) -> pd.Series:
    return series.str.strip().str.upper().map(lambda d: DEPOT_LOOKUP.get(d, d))


def df_to_csv_bytes(df: pd.DataFrame) -> bytes:
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"], errors="coerce").dt.strftime("%Y-%m-%d")
    return out.to_csv(index=False).encode("utf-8")


def derive_filename_service(df: pd.DataFrame) -> str:
    """ops_daily_service_YYYY-MM-DD.csv or ops_daily_service.csv"""
    unique_dates = pd.to_datetime(df["date"], errors="coerce").dt.normalize().dropna().unique()
    if len(unique_dates) == 1:
        return f"ops_daily_service_{pd.Timestamp(unique_dates[0]).strftime('%Y-%m-%d')}.csv"
    return "ops_daily_service.csv"


def derive_filename_daily(df: pd.DataFrame) -> str:
    """ops_daily_YYYY-MM-DD.csv or ops_daily.csv"""
    unique_dates = pd.to_datetime(df["date"], errors="coerce").dt.normalize().dropna().unique()
    if len(unique_dates) == 1:
        return f"ops_daily_{pd.Timestamp(unique_dates[0]).strftime('%Y-%m-%d')}.csv"
    return "ops_daily.csv"


# ══════════════════════════════════════════════════════════════════════════
# FILE 1 — Day Service Report (.xlsx / sheet001.htm)
# ══════════════════════════════════════════════════════════════════════════

def read_day_service_report(uploaded_file) -> pd.DataFrame:
    uploaded_file.seek(0)
    content = uploaded_file.read()

    # Try XLSX
    try:
        df = pd.read_excel(io.BytesIO(content), engine="openpyxl")
        if not df.empty:
            return df
    except Exception:
        pass

    # Try HTML (sheet001.htm)
    try:
        html_str = content.decode("utf-8")
    except UnicodeDecodeError:
        html_str = content.decode("latin-1")

    html_clean = re.sub(r' xmlns(?::\w+)?="[^"]*"', "", html_str)
    html_clean = re.sub(r"<html[^>]*>", "<html>", html_clean, count=1, flags=re.IGNORECASE)
    soup = BeautifulSoup(html_clean, "html.parser")
    rows = soup.find_all("tr")

    if rows:
        data = [[c.get_text(strip=True) for c in row.find_all(["th", "td"])] for row in rows]
        data = [r for r in data if any(c.strip() for c in r)]
        if data:
            df = pd.DataFrame(data[1:], columns=data[0])
            df = df.replace("", pd.NA).dropna(how="all").reset_index(drop=True)
            return df

    raise ValueError(
        "Could not read the file. Upload a .xlsx (Save As from Excel) or sheet001.htm."
    )


def transform_day_service(raw_df: pd.DataFrame, sm_df) -> tuple[pd.DataFrame, dict]:
    """
    Pipeline for Day Service Report:
      1. Rename columns: Depot, Date, Ser No, OPD Kms, Engs, Seat Cap, Occupancy
      2. Fix depot names
      3. seat_kms = actual_kms * Seat Cap
      4. occupancy_ratio = Occupancy / 100
      5. passenger_kms = seat_kms * occupancy_ratio
      6. Blank occupancy_ratio & passenger_kms where OR > 3
      7. Deduplicate on depot+date+service_number (keep highest passenger_kms)
      8. Calculate actual_trips from service master
    """
    stats = {}
    df = raw_df.copy()
    df.columns = [str(c).strip() for c in df.columns]

    df = df.rename(columns={
        "Depot":     "depot",
        "Date":      "date",
        "Ser No":    "service_number",
        "OPD Kms":   "actual_kms",
        "Engs":      "revenue",
        "Seat Cap":  "_seat_cap",
        "Occupancy": "_occupancy_raw",
    })

    keep = ["depot", "date", "service_number", "actual_kms", "revenue", "_seat_cap", "_occupancy_raw"]
    df = df[[c for c in keep if c in df.columns]].copy()
    for col in ["actual_kms", "revenue", "_seat_cap", "_occupancy_raw"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    stats["rows_after_load"] = len(df)

    # Fix depot names
    before = df["depot"].str.strip().str.upper().unique()
    df["depot"] = apply_depot_lookup(df["depot"])
    stats["depots_remapped"] = int(sum(1 for d in before if DEPOT_LOOKUP.get(d, d) != d))

    # Filter to allowed depots only
    before_filter = len(df)
    df = df[df["depot"].isin(ALLOWED_DEPOTS)].copy()
    stats["rows_filtered_out"] = before_filter - len(df)

    df["seat_kms"]       = df["actual_kms"] * df["_seat_cap"]
    df["occupancy_ratio"] = (df["_occupancy_raw"] / 100).fillna(0)
    df["passenger_kms"]  = df["seat_kms"] * df["occupancy_ratio"]

    # Blank OR > 3
    mask = df["occupancy_ratio"] > 3
    df.loc[mask, "occupancy_ratio"] = None
    df.loc[mask, "passenger_kms"]   = None
    stats["blanked_high_or"] = int(mask.sum())

    # Deduplicate
    before_dup = len(df)
    df = (df.sort_values("passenger_kms", ascending=False)
            .drop_duplicates(subset=["depot", "date", "service_number"], keep="first")
            .sort_index())
    stats["removed_duplicates"] = before_dup - len(df)

    # actual_trips
    df["actual_trips"] = None
    if sm_df is not None:
        sm_lookup = sm_df[["depot", "service_number", "planned_kms", "planned_trips"]].copy()
        df = df.merge(sm_lookup, on=["depot", "service_number"], how="left")
        df["actual_trips"] = df.apply(
            lambda r: round(r["actual_kms"] * r["planned_trips"] / r["planned_kms"], 2)
            if pd.notna(r.get("planned_kms")) and r["planned_kms"] != 0 else None, axis=1
        )
        df = df.drop(columns=["planned_kms", "planned_trips"], errors="ignore")
        stats["trips_calculated"] = int(df["actual_trips"].notna().sum())
    else:
        stats["trips_calculated"] = 0

    df = df.drop(columns=["_seat_cap", "_occupancy_raw"], errors="ignore")
    final_cols = ["depot", "date", "service_number", "actual_kms",
                  "actual_trips", "seat_kms", "passenger_kms", "occupancy_ratio", "revenue"]
    df = df[[c for c in final_cols if c in df.columns]]
    df["date"]       = pd.to_datetime(df["date"], errors="coerce")
    df["actual_kms"] = pd.to_numeric(df["actual_kms"], errors="coerce").round(0).astype("Int64")

    stats["rows_final"] = len(df)
    return df, stats


# ══════════════════════════════════════════════════════════════════════════
# FILE 2 — Service Wise Report (.csv)
# ══════════════════════════════════════════════════════════════════════════

def transform_service_wise(uploaded_file) -> tuple[pd.DataFrame, dict]:
    """
    Pipeline for Service Wise Report CSV:
      1. Read CSV, rename: Depot→depot, RPT_DATE→date,
         Psng_Total→passengers_per_day, OPD_KMS→actual_kms, OR_Total→occupancy_ratio
      2. Fix depot names
      3. occupancy_ratio = OR_Total / 100
      4. Blank occupancy_ratio > 2.0
      5. Deduplicate on depot+date (keep first)
    Output columns: depot, date, passengers_per_day, actual_kms, occupancy_ratio
    """
    stats = {}
    uploaded_file.seek(0)
    df = pd.read_csv(uploaded_file)
    df.columns = [str(c).strip() for c in df.columns]

    df = df.rename(columns={
        "Depot":      "depot",
        "RPT_DATE":   "date",
        "Psng_Total": "passengers_per_day",
        "OPD_KMS":    "actual_kms",
        "OR_Total":   "occupancy_ratio",
    })

    keep = ["depot", "date", "passengers_per_day", "actual_kms", "occupancy_ratio"]
    df = df[[c for c in keep if c in df.columns]].copy()

    for col in ["passengers_per_day", "actual_kms", "occupancy_ratio"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    stats["rows_after_load"] = len(df)

    # Fix depot names
    before = df["depot"].str.strip().str.upper().unique()
    df["depot"] = apply_depot_lookup(df["depot"])
    stats["depots_remapped"] = int(sum(1 for d in before if DEPOT_LOOKUP.get(d, d) != d))

    # Filter to allowed depots only
    before_filter = len(df)
    df = df[df["depot"].isin(ALLOWED_DEPOTS)].copy()
    stats["rows_filtered_out"] = before_filter - len(df)

    # occupancy_ratio = OR_Total / 100
    df["occupancy_ratio"] = df["occupancy_ratio"] / 100

    # Blank OR > 2.0
    mask = df["occupancy_ratio"] > 2.0
    df.loc[mask, "occupancy_ratio"] = None
    stats["blanked_high_or"] = int(mask.sum())

    # Deduplicate on depot+date
    before_dup = len(df)
    df = df.drop_duplicates(subset=["depot", "date"], keep="first")
    stats["removed_duplicates"] = before_dup - len(df)

    df["date"]              = pd.to_datetime(df["date"], dayfirst=True, errors="coerce")
    df["actual_kms"]        = pd.to_numeric(df["actual_kms"], errors="coerce").round(0).astype("Int64")
    df["passengers_per_day"] = pd.to_numeric(df["passengers_per_day"], errors="coerce").round(0).astype("Int64")

    stats["rows_final"] = len(df)
    return df, stats


# ══════════════════════════════════════════════════════════════════════════
# UI
# ══════════════════════════════════════════════════════════════════════════

st.subheader("1. Upload Files")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**📊 Ops_Daily_Service_Master**")
    xlsx_file = st.file_uploader(
        "day_service_report",
        type=["xlsx", "htm", "html"],
        label_visibility="collapsed",
        help="Open the .xls in Excel → File → Save As → Excel Workbook (.xlsx)",
    )

with col2:
    st.markdown("**📋 Ops_Daily**")
    csv_file = st.file_uploader(
        "service_wise_report",
        type=["csv"],
        label_visibility="collapsed",
        help="Upload the service_wise_report CSV file",
    )

# ── Load service master from disk ─────────────────────────────────────────
sm_df = None
if os.path.exists(SERVICE_MASTER_FILE):
    try:
        sm_df = pd.read_csv(SERVICE_MASTER_FILE)
        sm_df.columns = [c.strip().lower().replace(" ", "_") for c in sm_df.columns]
        st.caption(f"✅ Service master auto-loaded: {SERVICE_MASTER_FILE}  ({len(sm_df):,} rows)")
    except Exception:
        st.caption("⚠️ Service master found but could not be read — actual_trips will be blank.")
else:
    st.caption(f"⚠️ Service master not found at `{SERVICE_MASTER_FILE}` — actual_trips will be blank.")

st.divider()

# ── Transform button ──────────────────────────────────────────────────────
#st.subheader("2. Transform")

if xlsx_file is None and csv_file is None:
    st.info("Upload at least one file above to enable transformation.")
    st.stop()

if st.button("⚙️ Run Transformation", type="primary", use_container_width=True):
    with st.spinner("Running transformation pipeline…"):

        results = {}  # key → {df, filename, stats}

        # ── Day Service Report ────────────────────────────────────────────
        if xlsx_file is not None:
            try:
                raw_df  = read_day_service_report(xlsx_file)
                out_df, stats = transform_day_service(raw_df, sm_df)
                filename = derive_filename_service(out_df)
                results["day_service"] = {"df": out_df, "filename": filename, "stats": stats}
            except Exception as e:
                st.error(f"Day Service Report failed: {e}")
                st.exception(e)

        # ── Service Wise Report ───────────────────────────────────────────
        if csv_file is not None:
            try:
                out_df, stats = transform_service_wise(csv_file)
                filename = derive_filename_daily(out_df)
                results["service_wise"] = {"df": out_df, "filename": filename, "stats": stats}
            except Exception as e:
                st.error(f"Service Wise Report failed: {e}")
                st.exception(e)

        st.session_state["results"]     = results
        st.session_state["transformed"] = True

# ── Results ───────────────────────────────────────────────────────────────
if st.session_state.get("transformed"):

    results = st.session_state.get("results", {})
    if not results:
        st.stop()

    # ── Tabs — one per file processed ─────────────────────────────────────
    tab_labels = []
    if "day_service" in results:
        tab_labels.append("📊 Ops_Daily_Service_Master")
    if "service_wise" in results:
        tab_labels.append("📋 Ops_Daily")

    tabs = st.tabs(tab_labels)
    tab_keys = [k for k in ["day_service", "service_wise"] if k in results]

    for tab, key in zip(tabs, tab_keys):
        r        = results[key]
        out_df   = r["df"]
        filename = r["filename"]
        stats    = r["stats"]

        with tab:
            st.divider()
            st.subheader("Transformation Summary")

            m1, m2, m3, m4, m5 = st.columns(5)
            m1.metric("Rows Loaded",          f"{stats.get('rows_after_load', 0):,}")
            m2.metric("Depots Remapped",      f"{stats.get('depots_remapped', 0):,}")
            m3.metric("Filtered Out",         f"{stats.get('rows_filtered_out', 0):,}")
            m4.metric("Blanked (High OR)",    f"{stats.get('blanked_high_or', 0):,}")
            m5.metric("Removed (Duplicates)", f"{stats.get('removed_duplicates', 0):,}")

            if key == "day_service":
                m5, m6 = st.columns(2)
                m5.metric("Trips Calculated", f"{stats.get('trips_calculated', 0):,}")
                m6.metric("Final Rows",       f"{stats.get('rows_final', 0):,}")
            else:
                st.metric("Final Rows", f"{stats.get('rows_final', 0):,}")

            st.divider()
            st.subheader("Preview")
            st.caption(f"Output filename: **{filename}**")

            # Reset index to show 1, 2, 3... after filtering
            display_df = out_df.copy().reset_index(drop=True)
            display_df.index = display_df.index + 1
            display_df["date"] = display_df["date"].dt.strftime("%Y-%m-%d")

            for col in ["seat_kms", "passenger_kms", "revenue"]:
                if col in display_df.columns:
                    display_df[col] = display_df[col].apply(
                        lambda x: f"{x:,.2f}" if pd.notna(x) else "—"
                    )
            if "passengers_per_day" in display_df.columns:
                display_df["passengers_per_day"] = display_df["passengers_per_day"].apply(
                    lambda x: str(int(x)) if pd.notna(x) else "—"
                )
            if "actual_kms" in display_df.columns:
                display_df["actual_kms"] = display_df["actual_kms"].apply(
                    lambda x: str(int(x)) if pd.notna(x) else "—"
                )
            if "occupancy_ratio" in display_df.columns:
                display_df["occupancy_ratio"] = display_df["occupancy_ratio"].apply(
                    lambda x: f"{x:.2f}" if pd.notna(x) else "—"
                )

            st.dataframe(display_df, use_container_width=True, height=420)

            st.divider()
            st.subheader("Export")

            csv_bytes = df_to_csv_bytes(out_df)
            col_dl, col_mv = st.columns(2)

            with col_dl:
                st.download_button(
                    label="⬇️ Download CSV",
                    data=csv_bytes,
                    file_name=filename,
                    mime="text/csv",
                    use_container_width=True,
                    key=f"dl_{key}",
                )

            with col_mv:
                if st.button("📁 Move to Inbound Folder", use_container_width=True, key=f"mv_{key}"):
                    if not os.path.isdir(INBOUND_FOLDER):
                        st.error(
                            f"Inbound folder not found:\n`{INBOUND_FOLDER}`\n\n"
                            "Update the `INBOUND_FOLDER` path at the top of this script."
                        )
                    else:
                        dest_path = os.path.join(INBOUND_FOLDER, filename)
                        try:
                            with open(dest_path, "wb") as f:
                                f.write(csv_bytes)
                            st.success(f"✅ Saved to:\n`{dest_path}`")
                        except Exception as e:
                            st.error(f"Failed: {e}")

            st.caption(
                f"Inbound folder: `{INBOUND_FOLDER}` — "
                "Update `INBOUND_FOLDER` at the top of the script if the path changes."
            )