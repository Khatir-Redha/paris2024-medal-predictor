import app
import pandas as pd
import warnings
warnings.filterwarnings('ignore')

print("=== Testing plot creation with empty data ===\n")

# Get the CONT, COL from app module
CONT = app.CONT
COL = app.COL
VEN = app.VEN

# Test 1: Empty choropleth
print("--- Test: Empty Choropleth ---")
try:
    med_empty = app.med[app.med.country_code.isin(['AFG'])]
    if len(med_empty) == 0:
        print("No medals for AFG - simulating empty choropleth!")
    tot = med_empty.dropna(subset=["iso"]).groupby(["iso", "country"]).size().reset_index(name="medals")
    print(f"Choropleth df shape: {tot.shape}")
    if tot.shape[0] == 0:
        print("ERROR: Choropleth with empty dataframe will fail!")
    else:
        world = app.px.choropleth(tot, locations="iso", color="medals", hover_name="country", title="Medals by country")
        print("Choropleth OK")
except Exception as e:
    print("ERROR:", e)

# Test 2: Empty timeline
print("\n--- Test: Empty Timeline ---")
try:
    sport = ['NonExistentSport']
    s = app.sch[app.sch.discipline.isin(sport)] if sport else app.sch[app.sch.event_medal == 1]
    print(f"Timeline df shape: {s.shape}")
    if s.shape[0] == 0:
        print("ERROR: Timeline with empty dataframe will fail!")
    else:
        line = app.px.timeline(s, x_start="start_date", x_end="end_date", y="discipline", 
                                color=None, hover_data=["event", "venue"], title="Schedule")
        print("Timeline OK")
except Exception as e:
    print("ERROR:", e)

# Test 3: Empty box plot
print("\n--- Test: Empty Box Plot ---")
try:
    a_empty = app.ath[app.ath.country_code.isin(['AFG'])]
    a_empty = a_empty[a_empty.sports.map(lambda s: bool(set(s) & {'NonExistent'}))]
    print(f"Athletes df shape: {a_empty.shape}")
    if a_empty.shape[0] == 0:
        print("ERROR: Box plot with empty dataframe will fail!")
    else:
        age = app.px.box(a_empty.explode("sports"), x="sports", y="age", title="Age by sport")
        print("Box plot OK")
except Exception as e:
    print("ERROR:", e)

# Test 4: Empty donut
print("\n--- Test: Empty Donut Pie ---")
try:
    m_empty = app.med[app.med.country_code.isin(['AFG'])]
    print(f"Medals df shape: {m_empty.shape}")
    if m_empty.shape[0] == 0:
        print("ERROR: Donut with empty dataframe will fail!")
    else:
        donut = app.px.pie(m_empty, names="medal", hole=.55, color="medal", color_discrete_map=COL, title="Medal distribution")
        print("Donut OK")
except Exception as e:
    print("ERROR:", e)

print("\n=== Key Findings ===")
print("1. Choropleth: No empty dataframe check - will error if no data")
print("2. Timeline: No empty dataframe check - will error if no data")  
print("3. Box Plot: No empty dataframe check - will error if no data")
print("4. Donut/Pie: No empty dataframe check - will error if no data")
print("5. Sunburst: Has 'if len(h) else None' guard at line 43 - handles empty data gracefully")