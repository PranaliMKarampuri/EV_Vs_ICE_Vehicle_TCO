# ⚡ EV vs ICE Vehicle Cost Comparison Dashboard

An interactive data analytics dashboard built using **Python and Streamlit** to compare the total running and ownership costs of Electric Vehicles (EVs) and Internal Combustion Engine (ICE) vehicles.

The dashboard helps users understand how much money they can save by switching from a conventional fuel-powered vehicle to an electric vehicle over a selected ownership period.

## 🚀 Key Features

- **Interactive Cost Comparison:** Compare EV and ICE vehicle expenses in real time.
- **Driving Assumptions:** Customize daily distance and ownership duration.
- **Vehicle Purchase Cost:** Enter EV and ICE vehicle purchase prices.
- **Fuel & Electricity Costs:** Adjust petrol prices, mileage, electricity rates, and energy consumption.
- **Maintenance Comparison:** Include maintenance expenses per kilometre.
- **5-Year Cost Projection:** Calculate long-term running costs and savings.
- **Cumulative Savings Analysis:** Visualize year-by-year savings.
- **Break-Even Calculator:** Estimate how long EV running-cost savings take to recover the additional purchase price.
- **Data Visualization:** Interactive charts and financial summaries.

## 🛠️ Technologies Used

- Python
- Streamlit
- Pandas
- Plotly

## 📊 Default Example

Based on the sample vehicle data:

| Parameter | ICE Vehicle | EV Vehicle |
|---|---:|---:|
| Daily Distance | 100 km | 100 km |
| Fuel/Energy Cost | ₹8.00/km | ₹3.25/km |
| Maintenance Cost | ₹0.50/km | ₹0.20/km |
| Total Running Cost | ₹8.50/km | ₹3.45/km |
| Daily Cost | ₹850 | ₹345 |
| Annual Cost | ₹3,10,250 | ₹1,25,925 |
| 5-Year Cost | ₹15,51,250 | ₹6,29,625 |

**Estimated 5-Year Savings: ₹9,21,625**

## Run the application

```bash
streamlit run ev_vs_ice_dashboard.py
```

The dashboard will open in your default web browser.

## 🎯 Project Objective

The main objective of this project is to provide a simple financial comparison between electric and conventional vehicles, helping users make informed vehicle-purchasing decisions through interactive data analysis and long-term cost projections.

## 🔮 Future Enhancements

- Petrol and electricity price inflation forecasting.
- Battery replacement cost estimation.
- Vehicle resale value comparison.
- Loan EMI and interest calculations.
- Insurance and annual servicing costs.
- Advanced Total Cost of Ownership (TCO) analysis.

---

**Developed using Python | Streamlit | Pandas | Plotly**

*Making vehicle cost comparisons smarter through data analytics.*
