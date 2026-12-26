import app

print("--- Testing Empty Medals (types=[]) ---")
try:
    res = app.overview(noc=[], sport=[], types=[])
    print("Success with types=[]!")
except Exception as e:
    print("ERROR with types=[]:", e)
    import traceback
    traceback.print_exc()

print("\n--- Testing Country with 0 medals ('AFG') ---")
try:
    res = app.overview(noc=['AFG'], sport=[], types=list(app.COL.keys()))
    print("Success with AFG!")
except Exception as e:
    print("ERROR with AFG:", e)
    import traceback
    traceback.print_exc()

print("\n--- Testing Sport with no athletes or schedules ---")
try:
    res = app.overview(noc=['AFG'], sport=['Swimming'], types=list(app.COL.keys()))
    print("Success with AFG + Swimming!")
except Exception as e:
    print("ERROR with AFG + Swimming:", e)
    import traceback
    traceback.print_exc()
