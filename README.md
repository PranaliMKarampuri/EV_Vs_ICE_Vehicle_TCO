# ⚡ EV vs ICE Vehicle Cost Comparison Dashboard

An interactive Python and Streamlit dashboard for comparing the running costs and estimated total cost of ownership (TCO) of electric and internal combustion engine small commercial vehicles (SCVs) and pickups in India.

## Key features

- Catalogue-driven vehicle selection with dependent dropdowns and no default vehicle selection.
- Separate ICE and EV sections with fuel-based filtering.
- Editable vehicle specifications, fuel prices, electricity tariffs and maintenance costs.
- Configurable driving distance, ownership period and driving days per year.
- Optional inclusion of vehicle purchase prices in ownership costs.
- Interactive cost charts, cumulative savings and break-even analysis, with slightly larger dashboard text for readability.
- Final vehicle specification comparison with side-by-side vehicle photos and a formatted Excel download.

## Installation and usage

Install Python and run the following commands from the project directory:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL displayed by Streamlit in your browser.

## Driving assumptions

| Parameter | Default | Allowed range |
|---|---:|---:|
| Daily distance | 100 km | 1–2,000 km |
| Ownership period | 5 years | 1–15 years |
| Driving days per year | 365 | 1–366 |

All three assumptions are editable in the sidebar.

## ICE vehicle selection

Select the vehicle using the following dependent dropdowns:

**Manufacturer → Segment → Model → Variant (Fuel Type)**

Only Diesel, Petrol and CNG+Petrol vehicles are included. The variant dropdown displays the corresponding fuel type in brackets. CNG+Petrol vehicles are evaluated using CNG; petrol-mode operation is not separately selectable.

After selection, the following values are populated from the catalogue or operating-cost defaults and can be edited:

- Ex-showroom price (₹)
- Payload (kg)
- Mileage / range (km/l or km/kg, as appropriate)
- Fuel price (₹/l or ₹/kg, as appropriate)
- ICE maintenance (₹/km)

## EV vehicle selection

**Manufacturer → Segment → Model**

Only electric vehicles are included. There are no separate variant or fuel type dropdowns. Each EV model must have a unique record within its manufacturer and segment.

Editable values:

- Ex-showroom price (₹)
- Payload (kg)
- Mileage (km/unit, equivalent to km/kWh)
- Electricity Cost (₹/unit)
- EV maintenance (₹/km)

## Default operating costs

| Parameter | Default |
|---|---:|
| Petrol | ₹111/l |
| Diesel | ₹97/l |
| CNG | ₹91/kg |
| Electricity | ₹13/unit |
| ICE maintenance | ₹0.50/km |
| EV maintenance | ₹0.20/km |

These are configurable assumptions, not live market prices.

The **Include vehicle purchase price** checkbox appears at the end of the sidebar and is checked by default. Uncheck it to compare running costs without purchase prices.

## Dashboard outputs

After both vehicles are selected and required numeric inputs are available, the dashboard displays:

1. Daily EV savings, ownership-period running-cost savings, total distance and savings per kilometre.
2. Per-kilometre and daily running-cost breakdowns.
3. Ownership-period cost projection and stacked running-cost chart.
4. Year-by-year cumulative running costs, savings and line chart.
5. Purchase price and break-even analysis when purchase prices are included.
6. Calculation assumptions and the final selected vehicle comparison table.

The final table includes catalogue details, edited specifications, operating fuel, operating mileage with its unit, fuel/electricity price and maintenance cost. Mileage and its unit appear together rather than in separate rows. Vehicle images appear in the first row of the bordered, highlighted comparison table. **Download comparison** exports a styled .xlsx file by default, with larger fonts, bold highlighted headers, borders, alternating row colours, spacing, and clickable vehicle photo links. This is the only comparison download button; the underlying vehicle catalogue remains a CSV file.

## Calculation methodology

- Total distance = daily distance × driving days per year × ownership years.
- ICE fuel cost per km = fuel price ÷ mileage (using matching litre or kilogram units).
- EV electricity cost per km = electricity price ÷ mileage in km/unit.
- Running cost per km = fuel or electricity cost per km + maintenance cost per km.
- Ownership-period running cost = running cost per km × total distance.
- Estimated TCO = ownership-period running cost + ex-showroom price (when enabled).
- EV savings = ICE cost − EV cost, using the corresponding running-cost or TCO basis.
- Break-even driving days = additional EV purchase cost ÷ daily running-cost savings, when both are positive. Estimated months use driving days per year divided by 12.

## Vehicle catalogue

The application automatically reads `vehicles.csv` from the same directory as `app.py`. There is no CSV upload control. To update the catalogue, replace this file while preserving the required headers:

```csv
Manufacturer,Segment,Model,Variant,Fuel Type,Ex-showroom Price INR,Mileage,Mileage Unit,Payload kg,Image URL
```

Image URL contains a direct HTTPS photo link for each vehicle. Manufacturer and automotive publication photos are representative of the selected model or variant; trims, colours and body styles may differ. External image hosts may change or block hotlinks. If a thumbnail fails to display, use its Open photo link or replace that URL in the catalogue. The Excel download contains clickable links instead of embedded photos.

Prices are in INR and payload is in kilograms. Use `km/l` for petrol/diesel, `km/kg` for CNG+Petrol, and `km/unit` or `km/kWh` for EV mileage. EV consumption supplied as `kWh/100 km` is converted to km/unit. Range per charge alone cannot establish energy efficiency; enter a suitable mileage manually if necessary. Missing or incompatible numeric values are not invented. Enter missing required values in the sidebar before calculating costs.

The catalogue includes vehicles from Mahindra & Mahindra Group, Tata Motors, Ashok Leyland and Maruti Suzuki. Specifications and prices may vary by variant, location and date; verify them before making purchasing decisions.

## Project structure

```text
.
├── app.py            # Streamlit application and cost calculations
├── vehicles.csv      # Vehicle catalogue
├── requirements.txt  # Python dependencies
└── README.md         # Project documentation
```

## Technologies used

Python, Streamlit, Pandas, Plotly and XlsxWriter (formatted Excel export).

## Limitations and future enhancements

The dashboard estimates purchase and running costs using constant user-provided rates. Financing, insurance, taxes, battery replacement, resale value and inflation are excluded. Actual mileage and costs vary with payload, driving conditions, charging losses and maintenance requirements. Payload is displayed for comparison but does not directly adjust the cost calculations.

Future enhancements could include financing and insurance, battery replacement and resale value, fuel-price inflation and payload-adjusted efficiency.

---

**Developed using Python | Streamlit | Pandas | Plotly**