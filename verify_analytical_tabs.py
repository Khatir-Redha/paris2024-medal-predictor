import pandas as pd
import gradio as gr
import app

print("Testing app data structures...")
print("Athletes total:", len(app.ath))
print("Medals total:", len(app.med))
print("Events total:", len(app.ev))
print("Schedules total:", len(app.sch))

print("\n--- Test 1: Default overview (no filters) ---")
try:
    res = app.overview(noc=[], sport=[], types=list(app.COL.keys()))
    print("Overview result returned successfully! Length of outputs:", len(res))
    print("KPI markdown:", res[0])
except Exception as e:
    print("Error in overview with no filters:", e)
    import traceback
    traceback.print_exc()

print("\n--- Test 2: Filter by Country ['FRA', 'USA'] ---")
try:
    res = app.overview(noc=['FRA', 'USA'], sport=[], types=list(app.COL.keys()))
    print("KPI markdown:", res[0])
except Exception as e:
    print("Error in overview with country filter:", e)
    import traceback
    traceback.print_exc()

print("\n--- Test 3: Filter by Sport ['Athletics', 'Swimming'] ---")
try:
    res = app.overview(noc=[], sport=['Athletics', 'Swimming'], types=list(app.COL.keys()))
    print("KPI markdown:", res[0])
except Exception as e:
    print("Error in overview with sport filter:", e)
    import traceback
    traceback.print_exc()

print("\n--- Test 4: Filter by Medal type ['Gold'] ---")
try:
    res = app.overview(noc=[], sport=[], types=['Gold'])
    print("KPI markdown:", res[0])
except Exception as e:
    print("Error in overview with medal filter:", e)
    import traceback
    traceback.print_exc()

print("\n--- Test 5: Empty filter combination (no medals/athletes match) ---")
try:
    res = app.overview(noc=['NON_EXISTENT'], sport=[], types=['Gold'])
    print("KPI markdown:", res[0])
except Exception as e:
    print("Error in overview with empty results:", e)
    import traceback
    traceback.print_exc()

print("\n--- Test 6: Test Athlete Profile Card ---")
try:
    sample_code = app.ath.code.iloc[0]
    card_html = app.card(sample_code)
    print("Sample card HTML snippet:", card_html[:150])
except Exception as e:
    print("Error in athlete card:", e)
    import traceback
    traceback.print_exc()
