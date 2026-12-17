import streamlit as st
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(
    page_title="EV vs ICE Cost Comparison",
    page_icon="⚡",
    layout="wide",
)

# Slightly larger dashboard typography, including sidebar controls and data grids.
# Plotly chart text is adjusted separately in each chart layout.
st.markdown("""
<style>
html { font-size: 17px !important; }
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
[data-testid="stMain"] [data-testid="stWidgetLabel"] p {
    font-size: 1rem !important;
}
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] [data-baseweb="select"] {
    font-size: 1rem !important;
}
/* Keep native data grids inside their parent containers. Browser zoom on a grid
   changes its visual width after Streamlit measures it and can overlap columns. */
[data-testid="stDataFrame"] { min-width: 0; max-width: 100%; }
</style>
""", unsafe_allow_html=True)

# -----------------------------
# Helpers
# -----------------------------
def inr(value):
    """Format a number as Indian Rupees."""
    return f"₹{value:,.0f}"


def inr_per_km(value):
    return f"₹{value:,.2f}/km"


def safe_divide(a, b):
    return a / b if b else 0.0


# -----------------------------
# Header
# -----------------------------
st.title("⚡ EV vs ICE Vehicle Cost Comparison")
st.caption(
    "Compare running and maintenance costs over your chosen ownership period. "
    "Change the assumptions in the sidebar to update the dashboard instantly."
)

# -----------------------------
# Inputs
# -----------------------------
st.sidebar.header("Driving assumptions")

daily_km = st.sidebar.number_input(
    "Daily distance (km)",
    min_value=1,
    max_value=2000,
    value=100,
    step=5
)

ownership_years = st.sidebar.slider(
    "Ownership period (years)",
    min_value=1,
    max_value=15,
    value=5
)

days_per_year = st.sidebar.number_input(
    "Driving days per year",
    min_value=1,
    max_value=366,
    value=365
)

from pathlib import Path
import hashlib

raw = Path(__file__).with_name('vehicles.csv').read_bytes()
import io
catalog = pd.read_csv(io.BytesIO(raw)).fillna('')
required = ['Manufacturer','Segment','Model','Variant','Fuel Type','Ex-showroom Price INR','Mileage','Mileage Unit','Payload kg']
if not set(required).issubset(catalog.columns):
    st.error('CSV missing columns: ' + ', '.join(sorted(set(required)-set(catalog.columns))))
    st.stop()
version = hashlib.sha256(raw).hexdigest()[:12]

def select_vehicle(kind):
    st.sidebar.header(kind + ' vehicle')
    normalized = catalog['Fuel Type'].astype(str).str.lower().str.replace(r'\s+', '', regex=True)
    allowed = {'electric', 'ev', 'bev'} if kind == 'EV' else {'diesel', 'petrol', 'cng+petrol'}
    subset = catalog[normalized.isin(allowed)].copy()
    key = kind + version
    for field in ['Manufacturer', 'Segment', 'Model']:
        options = sorted(subset[field].astype(str).unique())
        selected = st.sidebar.selectbox(field, options, key=key+field, index=None, placeholder='Select '+field)
        if selected is None:
            return None, None
        subset = subset[subset[field].astype(str)==selected]
        key += '|'+selected
    if kind == 'ICE':
        options = list(subset.index)
        idx = st.sidebar.selectbox('Variant', options, index=None, placeholder='Select variant', key=key+'variant',
            format_func=lambda i: f"{subset.loc[i, 'Variant']} ({subset.loc[i, 'Fuel Type']})")
        if idx is None:
            return None, None
    else:
        if len(subset) != 1:
            st.sidebar.error('Multiple EV records for this model. Please make EV models unique in vehicles.csv.')
            return None, None
        idx = subset.index[0]
    row = subset.loc[idx].to_dict()
    key += '|'+str(idx)
    def number(field, label, step=1.0, minimum=0.0):
        value = pd.to_numeric(row[field], errors='coerce')
        return st.sidebar.number_input(label, min_value=minimum, value=None if pd.isna(value) or value < minimum else float(value), step=step, key=key+field)
    details = row.copy()
    details['Ex-showroom Price INR'] = number('Ex-showroom Price INR','Ex-showroom price (₹)',1000.0)
    details['Payload kg'] = number('Payload kg','Payload (kg)')
    unit = 'km/unit' if kind == 'EV' else ('km/kg' if str(row['Fuel Type']).lower().replace(' ', '') == 'cng+petrol' else 'km/l')
    original = str(row['Mileage Unit']).strip().lower()
    if kind == 'EV' and original == 'kwh/100 km':
        v = pd.to_numeric(row['Mileage'], errors='coerce')
        row['Mileage'] = 100/v if pd.notna(v) and v>0 else None
    elif original != unit and not (kind == 'EV' and original == 'km/kwh'):
        row['Mileage'] = None
        st.sidebar.caption('Enter mileage in the displayed unit; range alone cannot be converted without battery or fuel capacity.')
    details['Mileage'] = number('Mileage', ('Mileage' if kind == 'EV' else 'Mileage / range') + f' ({unit})',0.1,0.01)
    details['Mileage Unit'] = unit
    return details, key

ice, ik = select_vehicle('ICE')
if ice is not None:
    fuel = 'CNG' if str(ice['Fuel Type']).lower().replace(' ', '') == 'cng+petrol' else str(ice['Fuel Type']).strip().title()
    fuel_unit = 'kg' if fuel == 'CNG' else 'l'
    expected = ice['Mileage Unit']
    ice_mileage = ice['Mileage']
    petrol_price = st.sidebar.number_input(f'Fuel price (₹/{fuel_unit})',min_value=0.0,value={'Petrol':111.0,'Diesel':97.0,'CNG':91.0}[fuel],key=ik+'price')
    ice_maintenance = st.sidebar.number_input('ICE maintenance (₹/km)',min_value=0.0,value=0.50,step=0.05)
ev, ek = select_vehicle('EV')
if ev is not None:
    ev_energy_per_100km = 100/ev['Mileage'] if ev['Mileage'] else None
    electricity_price = st.sidebar.number_input('Electricity Cost (₹/unit)',min_value=0.0,value=13.0,step=0.5)
    ev_maintenance = st.sidebar.number_input('EV maintenance (₹/km)',min_value=0.0,value=0.20,step=0.05)
include_purchase = st.sidebar.checkbox('Include vehicle purchase price',value=True)
if ice is None or ev is None:
    st.info('Select an ICE vehicle and an EV using the sidebar to view the comparison.')
    st.stop()
ice_purchase = ice['Ex-showroom Price INR'] if include_purchase else 0.0
ev_purchase = ev['Ex-showroom Price INR'] if include_purchase else 0.0
def valid_image_url(value):
    """Only allow ordinary HTTPS photo links (never HTML or local files)."""
    from urllib.parse import urlsplit
    url = str(value or "").strip()
    try:
        parsed = urlsplit(url)
        if parsed.scheme == "https" and parsed.hostname and not parsed.username and not parsed.password:
            return url
    except ValueError:
        pass
    return ""


def formatted_comparison_html(comparison, vehicles):
    """Render a readable, bordered comparison with model photos in the first row."""
    from html import escape

    def image_cell(value, vehicle):
        url = valid_image_url(value)
        name = f"{vehicle.get('Manufacturer', '')} {vehicle.get('Model', '')} {vehicle.get('Variant', '')}".strip()
        if not url:
            return '<span class="vehicle-photo-missing">Photo not available</span>'
        safe_url = escape(url, quote=True)
        safe_name = escape(name, quote=True)
        return (
            f'<a href="{safe_url}" target="_blank" rel="noopener noreferrer">'
            f'<img src="{safe_url}" alt="{safe_name} – representative vehicle photo" '
            'referrerpolicy="no-referrer" loading="lazy"></a>'
            f'<a class="vehicle-photo-link" href="{safe_url}" target="_blank" '
            'rel="noopener noreferrer">Open photo</a>'
        )

    labels = ["Specification", *comparison.columns]
    header = "".join(f'<th scope="col">{escape(label)}</th>' for label in labels)
    rows = []
    for label, values in comparison.iterrows():
        is_image = label == "Image URL"
        content = (
            [image_cell(value, vehicle) for value, vehicle in zip(values, vehicles)]
            if is_image else [escape(str(value)) for value in values]
        )
        row_label = "Vehicle photo" if is_image else escape(str(label))
        row_class = ' class="photo-row"' if is_image else ""
        cells = "".join(f"<td>{value}</td>" for value in content)
        rows.append(f'<tr{row_class}><th scope="row">{row_label}</th>{cells}</tr>')

    return """
<style>
.vehicle-comparison-wrap { width: 100%; overflow-x: auto; border-radius: 12px; }
.vehicle-comparison {
    border-collapse: collapse; width: 100%; table-layout: fixed; min-width: 480px;
    font-size: 1rem; line-height: 1.5; background: #fff; color: #243546;
    border: 1px solid #b8c7d4;
}
.vehicle-comparison th, .vehicle-comparison td {
    border: 1px solid #ccd7e0; padding: 12px 15px; text-align: left;
    vertical-align: middle; overflow-wrap: anywhere;
}
.vehicle-comparison thead th {
    background: #233b50; color: #fff; font-weight: 700; text-align: center;
    font-size: 1.08rem;
}
.vehicle-comparison thead th:first-child { width: 28%; text-align: left; }
.vehicle-comparison thead th:nth-child(2) { border-top: 4px solid #c8793e; }
.vehicle-comparison thead th:nth-child(3) { border-top: 4px solid #189577; }
.vehicle-comparison tbody th {
    background: #edf3f7; font-weight: 650; color: #233b50;
}
.vehicle-comparison tbody tr:nth-child(even) td { background: #f6f8fb; }
.vehicle-comparison tbody .photo-row td { text-align: center; background: #fff; }
.vehicle-comparison img {
    display: block; width: 100%; max-width: 360px; height: 175px;
    margin: 0 auto 6px; object-fit: contain; border-radius: 7px;
    background: #fff;
}
.vehicle-comparison .vehicle-photo-link {
    display: inline-block; color: #28658e; text-decoration: underline; font-size: 0.88rem;
}
.vehicle-comparison .vehicle-photo-missing { color: #64748b; font-size: 0.95rem; }
@media (max-width: 700px) {
    .vehicle-comparison th, .vehicle-comparison td { padding: 9px; }
    .vehicle-comparison img { height: 110px; }
}
</style>
""" + '<div class="vehicle-comparison-wrap"><table class="vehicle-comparison"><thead><tr>' + header + '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>'


def comparison_excel(comparison):
    """Make a formatted Excel snapshot, using live photo hyperlinks rather than hotlinking images into the workbook."""
    import xlsxwriter

    output = io.BytesIO()
    with xlsxwriter.Workbook(output, {"in_memory": True, "strings_to_formulas": False, "strings_to_urls": False}) as workbook:
        sheet = workbook.add_worksheet("Vehicle comparison")
        sheet.hide_gridlines(2)
        sheet.set_column(0, 0, 35)
        sheet.set_column(1, 2, 46)
        sheet.set_landscape()
        sheet.set_paper(9)
        sheet.fit_to_pages(1, 1)
        sheet.set_margins(0.25, 0.25, 0.25, 0.25)
        sheet.freeze_panes(1, 1)
        base = {"font_name": "Calibri", "font_size": 12, "border": 1,
                "border_color": "#D0DCE5", "valign": "vcenter", "text_wrap": True}
        heading = workbook.add_format({**base, "bold": True, "font_color": "#FFFFFF",
                                       "bg_color": "#233B50", "align": "center"})
        ice_heading = workbook.add_format({**base, "bold": True, "font_color": "#FFFFFF",
                                           "bg_color": "#9E522A", "align": "center"})
        ev_heading = workbook.add_format({**base, "bold": True, "font_color": "#FFFFFF",
                                          "bg_color": "#196B5D", "align": "center"})
        label_format = workbook.add_format({**base, "bold": True, "bg_color": "#EAF1F6",
                                            "font_color": "#233B50"})
        value_formats = [
            workbook.add_format({**base, "bg_color": color, "font_color": "#243546"})
            for color in ("#FFFFFF", "#F6F8FB")
        ]
        price_formats = [
            workbook.add_format({**base, "bg_color": color, "font_color": "#243546",
                                 "align": "right", "num_format": '"₹"#,##0.00'})
            for color in ("#FFFFFF", "#F6F8FB")
        ]
        numeric_formats = [
            workbook.add_format({**base, "bg_color": color, "font_color": "#243546",
                                 "align": "right", "num_format": "#,##0.##"})
            for color in ("#FFFFFF", "#F6F8FB")
        ]
        link = workbook.add_format({**base, "font_color": "#24648C", "underline": True,
                                    "bg_color": "#FFFFFF"})
        sheet.set_row(0, 31)
        for col, (label, fmt) in enumerate(zip(["Specification", *comparison.columns], [heading, ice_heading, ev_heading])):
            sheet.write(0, col, label, fmt)
        for row, (label, values) in enumerate(comparison.iterrows(), 1):
            sheet.write_string(row, 0, "Vehicle photo (link)" if label == "Image URL" else str(label), label_format)
            sheet.set_row(row, 30)
            for col, value in enumerate(values, 1):
                fmt = value_formats[(row - 1) % 2]
                if label == "Image URL" and valid_image_url(value):
                    sheet.write_url(row, col, valid_image_url(value), link, "Open vehicle photo")
                elif label in ("Ex-showroom Price INR", "Payload kg", "Maintenance (₹/km)"):
                    num = pd.to_numeric(value, errors="coerce")
                    if pd.notna(num):
                        fmt = price_formats[(row - 1) % 2] if label != "Payload kg" else numeric_formats[(row - 1) % 2]
                        sheet.write_number(row, col, float(num), fmt)
                    else:
                        sheet.write_string(row, col, str(value), fmt)
                else:
                    sheet.write_string(row, col, str(value), fmt)
        sheet.print_area(0, 0, len(comparison), 2)
    return output.getvalue()


def show_comparison():
    st.subheader('Selected vehicle specifications')
    comparison = pd.DataFrame({'ICE vehicle':ice,'EV':ev}).reindex(catalog.columns).drop(index=['Mileage','Mileage Unit'], errors='ignore')
    if 'Image URL' not in comparison.index:
        comparison.loc['Image URL'] = ['', '']
    comparison = comparison.reindex(['Image URL'] + [x for x in comparison.index if x != 'Image URL'])
    comparison.loc['Operating fuel'] = [fuel,'Electric']
    comparison.loc['Operating mileage'] = [
        f'{ice_mileage:.2f} {expected}' if ice_mileage else 'Not available',
        f'{100 / ev_energy_per_100km:.2f} km/unit' if ev_energy_per_100km else 'Not available',
    ]
    comparison.loc['Fuel / electricity price'] = [f'₹{petrol_price}/{fuel_unit}',f'₹{electricity_price}/unit']
    comparison.loc['Maintenance (₹/km)'] = [ice_maintenance,ev_maintenance]
    comparison = comparison.fillna('Not available').replace('', 'Not available')
    comparison.index.name = 'Specification'
    display = comparison.copy()
    for col in display.columns:
        price = pd.to_numeric(display.loc['Ex-showroom Price INR', col], errors='coerce')
        payload = pd.to_numeric(display.loc['Payload kg', col], errors='coerce')
        if pd.notna(price):
            display.loc['Ex-showroom Price INR', col] = f'₹{price:,.0f}'
        if pd.notna(payload):
            display.loc['Payload kg', col] = f'{payload:,.2f}'.rstrip('0').rstrip('.')
        display.loc['Maintenance (₹/km)', col] = f'₹{float(display.loc["Maintenance (₹/km)", col]):.2f}'
    st.markdown(formatted_comparison_html(display, (ice, ev)), unsafe_allow_html=True)
    st.caption('Representative model photos; colours, body styles and individual trims may differ. If a photo does not load, use its Open photo link.')
    st.download_button(
        'Download comparison',
        comparison_excel(comparison),
        'vehicle_comparison.xlsx',
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        use_container_width=True,
    )


if not ice_mileage or not ev_energy_per_100km or ice_purchase is None or ev_purchase is None:
    st.warning('Enter missing operating mileage, EV mileage and (if included) purchase prices to calculate costs.')
    show_comparison()
    st.stop()


# -----------------------------
# Calculations
# -----------------------------
total_days = ownership_years * days_per_year
total_distance = daily_km * total_days

ice_fuel_per_km = safe_divide(petrol_price, ice_mileage)

ev_energy_cost_per_km = safe_divide(
    ev_energy_per_100km * electricity_price,
    100
)

ice_total_per_km = ice_fuel_per_km + ice_maintenance
ev_total_per_km = ev_energy_cost_per_km + ev_maintenance

ice_daily_fuel = ice_fuel_per_km * daily_km
ice_daily_maintenance = ice_maintenance * daily_km
ice_daily_total = ice_total_per_km * daily_km

ev_daily_energy = ev_energy_cost_per_km * daily_km
ev_daily_maintenance = ev_maintenance * daily_km
ev_daily_total = ev_total_per_km * daily_km

daily_savings = ice_daily_total - ev_daily_total
monthly_savings = daily_savings * 30
annual_savings = daily_savings * days_per_year

ice_fuel_lifetime = ice_fuel_per_km * total_distance
ice_maintenance_lifetime = ice_maintenance * total_distance
ice_running_lifetime = ice_total_per_km * total_distance

ev_energy_lifetime = ev_energy_cost_per_km * total_distance
ev_maintenance_lifetime = ev_maintenance * total_distance
ev_running_lifetime = ev_total_per_km * total_distance

ice_tco = ice_running_lifetime + ice_purchase
ev_tco = ev_running_lifetime + ev_purchase

lifetime_savings = ice_tco - ev_tco
running_savings = ice_running_lifetime - ev_running_lifetime

savings_percent = (
    safe_divide(
        ice_total_per_km - ev_total_per_km,
        ice_total_per_km
    ) * 100
)


# -----------------------------
# KPI Cards
# -----------------------------
c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Daily EV savings",
    inr(daily_savings),
    f"{savings_percent:.2f}% lower running cost"
)

c2.metric(
    f"{ownership_years}-year running-cost savings",
    inr(running_savings)
)

c3.metric(
    "Total distance",
    f"{total_distance:,.0f} km"
)

c4.metric(
    "Savings per km",
    inr_per_km(ice_total_per_km - ev_total_per_km)
)

if daily_savings < 0:
    st.warning(
        "With the current assumptions, the EV costs more to run than the ICE vehicle."
    )
elif daily_savings == 0:
    st.info(
        "With the current assumptions, both vehicles have the same running cost."
    )


# -----------------------------
# Per-km and Daily Breakdown
# -----------------------------
st.subheader("1. Running-cost breakdown")

per_km_df = pd.DataFrame({
    "Cost component": ["Fuel / energy", "Maintenance", "Total running cost"],
    "ICE vehicle": [ice_fuel_per_km, ice_maintenance, ice_total_per_km],
    "EV": [ev_energy_cost_per_km, ev_maintenance, ev_total_per_km],
})

daily_df = pd.DataFrame({
    "Cost component": ["Fuel / energy", "Maintenance", "Total daily cost"],
    "ICE vehicle": [ice_daily_fuel, ice_daily_maintenance, ice_daily_total],
    "EV": [ev_daily_energy, ev_daily_maintenance, ev_daily_total],
})


def running_cost_tables_html(per_km, daily):
    """Responsive, equal-width cost tables that cannot overlap their neighbours."""
    from html import escape

    def table_html(heading, data):
        header = "".join(f'<th scope="col">{escape(str(col))}</th>' for col in data.columns)
        rows = []
        for label, ice_value, ev_value in data.itertuples(index=False, name=None):
            rows.append(
                f'<tr><th scope="row">{escape(str(label))}</th>'
                f'<td>₹{ice_value:,.2f}</td><td>₹{ev_value:,.2f}</td></tr>'
            )
        return (
            '<div class="running-cost-panel">'
            f'<h4>{escape(heading)}</h4>'
            '<table class="running-cost-table">'
            '<colgroup><col style="width:46%"><col style="width:27%"><col style="width:27%"></colgroup>'
            f'<thead><tr>{header}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
        )

    styles = """
<style>
.running-cost-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 390px), 1fr));
    gap: 1.25rem;
    width: 100%;
    min-width: 0;
    align-items: start;
}
.running-cost-panel { min-width: 0; max-width: 100%; }
.running-cost-panel h4 {
    margin: 0 0 0.85rem;
    padding: 0;
    font-size: 1.06rem;
    font-weight: 650;
    color: inherit;
}
.running-cost-grid .running-cost-table {
    width: 100%;
    max-width: 100%;
    margin: 0;
    table-layout: fixed;
    box-sizing: border-box;
    border-collapse: separate;
    border-spacing: 0;
    border: 1px solid color-mix(in srgb, currentColor 22%, transparent);
    border-radius: 9px;
    overflow: hidden;
    font-size: 1rem;
    line-height: 1.45;
    color: inherit;
}
.running-cost-grid .running-cost-table th,
.running-cost-grid .running-cost-table td {
    min-width: 0;
    box-sizing: border-box;
    padding: 0.65rem 0.7rem;
    white-space: normal;
    overflow-wrap: anywhere;
    vertical-align: middle;
    border: 0;
    border-bottom: 1px solid color-mix(in srgb, currentColor 16%, transparent);
    border-right: 1px solid color-mix(in srgb, currentColor 16%, transparent);
    color: inherit;
    background: transparent;
}
.running-cost-grid .running-cost-table tr > :last-child { border-right: 0; }
.running-cost-grid .running-cost-table tbody tr:last-child > * {
    border-bottom: 0;
    font-weight: 650;
    background: color-mix(in srgb, currentColor 5%, transparent);
}
.running-cost-grid .running-cost-table thead th {
    background: color-mix(in srgb, currentColor 9%, transparent);
    font-weight: 650;
}
.running-cost-grid .running-cost-table th { text-align: left; }
.running-cost-grid .running-cost-table td {
    text-align: right;
    font-variant-numeric: tabular-nums;
}
.running-cost-grid .running-cost-table tbody th { font-weight: 400; }
</style>
"""
    return (
        styles + '<div class="running-cost-grid">'
        + table_html("Cost per kilometre", per_km)
        + table_html("Daily cost", daily)
        + "</div>"
    )


st.markdown(running_cost_tables_html(per_km_df, daily_df), unsafe_allow_html=True)


# -----------------------------
# Ownership-period Comparison
# -----------------------------
st.subheader(f"2. {ownership_years}-year cost projection")

projection_df = pd.DataFrame({
    "Cost component": [
        "Fuel / electricity",
        "Maintenance",
        "Total running cost"
    ],
    "ICE vehicle": [
        ice_fuel_lifetime,
        ice_maintenance_lifetime,
        ice_running_lifetime
    ],
    "EV": [
        ev_energy_lifetime,
        ev_maintenance_lifetime,
        ev_running_lifetime
    ],
})

projection_df["Savings with EV"] = (
    projection_df["ICE vehicle"] - projection_df["EV"]
)

if include_purchase:
    purchase_row = pd.DataFrame({
        "Cost component": ["Purchase price"],
        "ICE vehicle": [ice_purchase],
        "EV": [ev_purchase],
        "Savings with EV": [ice_purchase - ev_purchase],
    })

    total_row = pd.DataFrame({
        "Cost component": ["Total cost of ownership"],
        "ICE vehicle": [ice_tco],
        "EV": [ev_tco],
        "Savings with EV": [lifetime_savings],
    })

else:
    total_row = pd.DataFrame({
        "Cost component": ["Total running cost"],
        "ICE vehicle": [ice_running_lifetime],
        "EV": [ev_running_lifetime],
        "Savings with EV": [running_savings],
    })

display_projection = pd.concat(
    [projection_df, purchase_row, total_row]
    if include_purchase
    else [projection_df, total_row],
    ignore_index=True
)

st.dataframe(
    display_projection.style.format({
        "ICE vehicle": "₹{:,.0f}",
        "EV": "₹{:,.0f}",
        "Savings with EV": "₹{:,.0f}",
    }),
    use_container_width=True,
    hide_index=True
)


# -----------------------------
# Stacked Bar Chart
# -----------------------------
st.markdown("### Running-cost comparison")

chart_df = pd.DataFrame({
    "Vehicle": ["ICE vehicle", "EV"],
    "Fuel / energy": [
        ice_fuel_lifetime,
        ev_energy_lifetime
    ],
    "Maintenance": [
        ice_maintenance_lifetime,
        ev_maintenance_lifetime
    ],
})

fig_cost = go.Figure()

fig_cost.add_trace(go.Bar(
    name="Fuel / electricity",
    x=chart_df["Vehicle"],
    y=chart_df["Fuel / energy"],
))

fig_cost.add_trace(go.Bar(
    name="Maintenance",
    x=chart_df["Vehicle"],
    y=chart_df["Maintenance"],
))

fig_cost.update_layout(
    font=dict(size=15),
    title_font=dict(size=19),
    legend=dict(font=dict(size=14), title=dict(font=dict(size=15))),
    xaxis=dict(tickfont=dict(size=14), title_font=dict(size=15)),
    yaxis=dict(tickfont=dict(size=14), title_font=dict(size=15)),
    hoverlabel=dict(font_size=15),
    barmode="stack",
    title=f"Running cost over {ownership_years} year(s)",
    yaxis_title="Cost (₹)",
    xaxis_title="Vehicle",
    legend_title="Cost component",
    height=390,
)

st.plotly_chart(
    fig_cost,
    use_container_width=True
)


# -----------------------------
# Year-by-year Cumulative Cost
# -----------------------------
st.subheader("3. Year-by-year cumulative running cost")

year_rows = []
cumulative_days = 0

for year in range(1, ownership_years + 1):
    cumulative_days += days_per_year

    distance_to_date = daily_km * cumulative_days

    ice_cost_to_date = ice_total_per_km * distance_to_date
    ev_cost_to_date = ev_total_per_km * distance_to_date

    year_rows.append({
        "Year": f"Year {year}",
        "Total distance (km)": distance_to_date,
        "ICE running cost": ice_cost_to_date,
        "EV running cost": ev_cost_to_date,
        "Cumulative savings": ice_cost_to_date - ev_cost_to_date,
    })

year_df = pd.DataFrame(year_rows)

st.dataframe(
    year_df.style.format({
        "Total distance (km)": "{:,.0f}",
        "ICE running cost": "₹{:,.0f}",
        "EV running cost": "₹{:,.0f}",
        "Cumulative savings": "₹{:,.0f}",
    }),
    use_container_width=True,
    hide_index=True
)


# -----------------------------
# Line Chart: ICE vs EV
# -----------------------------
fig_savings = go.Figure()

# ICE line - RED
fig_savings.add_trace(go.Scatter(
    x=year_df["Year"],
    y=year_df["ICE running cost"],
    mode="lines+markers",
    name="ICE vehicle",
    line=dict(color="red", width=3),
    marker=dict(color="red", size=8),
))

# EV line - DARK BLUE
fig_savings.add_trace(go.Scatter(
    x=year_df["Year"],
    y=year_df["EV running cost"],
    mode="lines+markers",
    name="EV",
    line=dict(color="darkblue", width=3),
    marker=dict(color="darkblue", size=8),
))

fig_savings.update_layout(
    font=dict(size=15),
    title_font=dict(size=19),
    legend=dict(font=dict(size=14), title=dict(font=dict(size=15))),
    xaxis=dict(tickfont=dict(size=14), title_font=dict(size=15)),
    yaxis=dict(tickfont=dict(size=14), title_font=dict(size=15)),
    hoverlabel=dict(font_size=15),
    title="Cumulative running cost: ICE vs EV",
    yaxis_title="Cumulative running cost (₹)",
    xaxis_title="Ownership period",
    legend_title="Vehicle",
    height=380,
)

st.plotly_chart(
    fig_savings,
    use_container_width=True
)


# -----------------------------
# Optional TCO / Break-even
# -----------------------------
if include_purchase:
    st.subheader("4. Purchase price and break-even")

    extra_ev_upfront = ev_purchase - ice_purchase

    if daily_savings > 0 and extra_ev_upfront > 0:
        break_even_days = extra_ev_upfront / daily_savings
        break_even_months = break_even_days / (days_per_year / 12)

        b1, b2, b3 = st.columns(3)

        b1.metric(
            "Extra EV upfront cost",
            inr(extra_ev_upfront)
        )

        b2.metric(
            "Estimated break-even",
            f"{break_even_months:,.1f} months"
        )

        b3.metric(
            "Net TCO savings at end",
            inr(lifetime_savings)
        )

        if break_even_days > total_days:
            st.info(
                "The EV does not recover its extra upfront cost "
                "within the selected ownership period."
            )
        else:
            st.success(
                "The estimated running-cost savings recover the extra "
                "EV purchase price within the selected period."
            )

    elif extra_ev_upfront <= 0:
        st.info(
            "The EV purchase price is not higher than the ICE purchase price, "
            "so there is no extra EV upfront cost to recover."
        )

    else:
        st.warning(
            "A break-even period cannot be calculated because the EV "
            "does not currently produce daily running-cost savings."
        )


# -----------------------------
# Assumptions and Notes
# -----------------------------
with st.expander("Calculation assumptions"):
    st.write(
        f"""
        - ICE fuel cost per km = fuel price ÷ mileage = ₹{petrol_price:,.2f} ÷ {ice_mileage:,.2f}
        - EV energy cost per km = (units per 100 km × electricity rate) ÷ 100
        - Total running cost per km = fuel/energy cost per km + maintenance per km
        - Monthly estimate uses 30 days.
        - Annual and ownership-period estimates use {days_per_year} driving days per year.
        - Purchase price is included only when selected. Financing, insurance, battery replacement, resale value, taxes and inflation are excluded.
        """
    )

st.caption(
    "This is an estimate based on the inputs you provide. Actual costs can vary with "
    "driving conditions, charging losses, service needs, fuel/electricity tariffs and usage."
)


# Final vehicle comparison
show_comparison()