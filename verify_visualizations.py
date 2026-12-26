import app
import pandas as pd

print("=== Testing visualizations with empty data ===")

print("\n--- Testing Sunburst with empty medals ---")
try:
    med_empty = app.med[app.med.country_code.isin(['AFG'])]  # May have 0 medals
    m_empty = med_empty.copy()
    print(f"Empty medals count: {len(m_empty)}")
    
    h = m_empty.groupby(["continent", "country", "discipline"]).size().reset_index(name="count")
    print(f"Sunburst data length: {len(h)}")
    
    if len(h) > 0:
        sun = app.px.sunburst(h, path=["continent", "country", "discipline"], values="count")
        print("Sunburst generated OK")
    else:
        print("Sunburst would be None (no data)")
except Exception as e:
    print("ERROR in sunburst:", e)
    import traceback
    traceback.print_exc()

print("\n--- Testing Choropleth with empty countries ---")
try:
    m_filtered = app.med[app.med.country_code.isin(['AFG'])]
    if len(m_filtered) == 0:
        print("No medals for AFG - choropleth would have no data points")
    tot = m_filtered.dropna(subset=["iso"]).groupby(["iso", "country"]).size().reset_index(name="medals")
    print(f"Choropleth data: {len(tot)} rows")
except Exception as e:
    print("ERROR in choropleth:", e)

print("\n--- Testing Timeline with empty schedules ---")
try:
    s = app.sch[app.sch.discipline.isin(['NonExistentSport'])]
    print(f"Filtered schedule rows: {len(s)}")
    if len(s) > 0:
        line = app.px.timeline(s, x_start="start_date", x_end="end_date", y="discipline", 
                                color=None, hover_data=["event", "venue"], title="Schedule")
        print("Timeline generated OK")
    else:
        print("Timeline would be created with empty schedule!")
except Exception as e:
    print("ERROR in timeline:", e)
    import traceback
    traceback.print_exc()

print("\n--- Testing Box Plot with empty athletes ---")
try:
    a_empty = app.ath[app.ath.country_code.isin(['AFG']) & app.ath.sports.map(lambda s: bool(set(s) & {'NonExistent'}))]
    print(f"Empty athletes after filter: {len(a_empty)}")
    if len(a_empty) > 0:
        age = app.px.box(a_empty.explode("sports"), x="sports", y="age", title="Age by sport")
        print("Box plot OK")
    else:
        print("Box plot would have no data!")
except Exception as e:
    print("ERROR in box plot:", e)

print("\n=== All edge case checks complete ===")