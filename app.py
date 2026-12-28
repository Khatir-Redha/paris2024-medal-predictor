import ast, html
import gradio as gr, pandas as pd, plotly.express as px
import ai_tab

read = lambda n: pd.read_csv(f"data/{n}.csv")
ath, med, ev, sch = read("athletes"), read("medals"), read("events"), read("schedules")
ath = ath[ath.function == "Athlete"].copy()
ath["sports"] = ath.disciplines.map(lambda s: [x.strip(" '\"") for x in s.strip("[]").split(",")])
ath["age"] = ((pd.Timestamp("2024-07-26") - pd.to_datetime(ath.birth_date)).dt.days / 365.25).round(1)
# NOC or NOC:ISO3, grouped by continent (AIN and EOR have no continent)
CONT = {"Africa": "ALG:DZA RSA:ZAF KEN ETH EGY TUN BOT:BWA UGA MAR CPV CIV ZAM:ZMB",
 "Asia": "CHN JPN KOR UZB IRI:IRN BRN:BHR TPE:TWN HKG PHI:PHL INA:IDN ISR KAZ THA PAK PRK KGZ IND TJK JOR MAS:MYS MGL:MNG QAT SGP",
 "Europe": "FRA NED:NLD GBR ITA GER:DEU HUN ESP SWE NOR IRL UKR ROU GEO BEL BUL:BGR SRB CZE DEN:DNK AZE CRO:HRV SLO:SVN AUT POL SUI:CHE POR:PRT GRE:GRC TUR ARM LTU MDA KOS:XKX CYP ALB SVK",
 "North America": "USA CAN JAM CUB GUA:GTM DOM LCA DMA MEX PAN GRN:GRD PUR:PRI",
 "South America": "BRA ECU ARG CHI:CHL COL PER", "Oceania": "AUS NZL FIJ:FJI"}
GEO = {p[:3]: (p[-3:], c) for c, v in CONT.items() for p in v.split()}
med["iso"] = med.country_code.map(lambda c: GEO.get(c, (None, "Other"))[0])
med["continent"] = med.country_code.map(lambda c: GEO.get(c, (None, "Other"))[1])
med["medal"] = med.medal_type.str.split().str[0]
COL = {"Gold": "#c9a227", "Silver": "#9aa4ad", "Bronze": "#a9642c"}
# Approximate coordinates: verify before presenting
VEN = pd.DataFrame([("Stade de France", 48.924, 2.360), ("Aquatics Centre", 48.924, 2.355),
 ("Bercy Arena", 48.839, 2.379), ("Eiffel Tower Stadium", 48.856, 2.298), ("Grand Palais", 48.866, 2.312),
 ("Invalides", 48.857, 2.313), ("Roland-Garros Stadium", 48.847, 2.249), ("Parc des Princes", 48.841, 2.253),
 ("La Concorde", 48.866, 2.321)], columns=["venue", "lat", "lon"])

def overview(noc, sport, types):
    a, m, e = ath, med[med.medal.isin(types)], ev
    if noc: a, m = a[a.country_code.isin(noc)], m[m.country_code.isin(noc)]
    if sport:
        a = a[a.sports.map(lambda s: bool(set(s) & set(sport)))]
        m, e = m[m.discipline.isin(sport)], e[e.sport.isin(sport)]
    k = (f"### {len(a):,} athletes · {a.country_code.nunique()} countries · "
         f"{a.sports.explode().nunique()} sports · {len(m):,} medals · {len(e)} events")
    g = m.groupby(["country_code", "medal"]).size().reset_index(name="count")
    top = m.country_code.value_counts().head(10).index
    donut = px.pie(m, names="medal", hole=.55, color="medal", color_discrete_map=COL, title="Medal distribution")
    bar = px.bar(g[g.country_code.isin(top)], x="country_code", y="count", color="medal",
                 color_discrete_map=COL, category_orders={"country_code": list(top)}, title="Top 10 countries")
    tot = m.dropna(subset=["iso"]).groupby(["iso", "country"]).size().reset_index(name="medals")
    world = px.choropleth(tot, locations="iso", color="medals", hover_name="country", title="Medals by country")
    h = m.groupby(["continent", "country", "discipline"]).size().reset_index(name="count")
    sun = px.sunburst(h, path=["continent", "country", "discipline"], values="count") if len(h) else None
    cg = m.groupby(["continent", "medal"]).size().reset_index(name="count")
    cont = px.bar(cg, x="continent", y="count", color="medal", barmode="group", color_discrete_map=COL)
    age = px.box(a.explode("sports"), x="sports", y="age", title="Age by sport")
    age_violin = px.violin(a, x="gender", y="age", box=True, title="Age by gender")
    gen = px.pie(a, names="gender", title="Gender")
    s = sch[sch.discipline.isin(sport)] if sport else sch[sch.event_medal == 1]
    line = px.timeline(s, x_start="start_date", x_end="end_date", y="discipline", color="phase" if sport else None,
                       hover_data=["event", "venue"], title="Schedule" if sport else "Medal sessions")
    line.update_layout(height=700, showlegend=False)
    names = gr.update(choices=list(zip(a.name + " (" + a.country_code + ")", a.code)), value=None)
    return k, donut, bar, world, sun, cont, age, age_violin, gen, line, names

def card(code):
    if code is None: return ""
    r = ath[ath.code == code].iloc[0]
    rows = {"Country": r.country_code, "Disciplines": ", ".join(r.sports), "Age": r.age, "Coach": r.coach}
    if r.height > 0: rows["Height"] = f"{r.height:.0f} cm"
    if r.weight > 0: rows["Weight"] = f"{r.weight:.0f} kg"
    body = "".join(f"<p><b>{k}:</b> {html.escape(str(v).replace('<br>', '; '))}</p>"
                   for k, v in rows.items() if pd.notna(v))
    return f"<div><div style='font-size:64px'>👤</div><h3>{html.escape(r['name'])}</h3>{body}</div>"

with gr.Blocks(title="Paris 2024") as demo:
    gr.Markdown("# Paris 2024 Olympics")
    with gr.Row():
        noc = gr.Dropdown(sorted(ath.country_code.unique()), multiselect=True, label="Country (NOC)")
        sport = gr.Dropdown(sorted(ath.sports.explode().unique()), multiselect=True, label="Sport")
        types = gr.CheckboxGroup(list(COL), value=list(COL), label="Medal type")
    k = gr.Markdown()
    with gr.Tab("Overview"):
        with gr.Row(): donut, bar = gr.Plot(), gr.Plot()
    with gr.Tab("Global"):
        world, sun, cont = gr.Plot(), gr.Plot(), gr.Plot()
    with gr.Tab("Athletes"):
        who = gr.Dropdown([], label="Search athlete", filterable=True)
        profile = gr.HTML()
        with gr.Row():
            age = gr.Plot()
            age_violin = gr.Plot()
        with gr.Row():
            gen = gr.Plot()
    with gr.Tab("Schedule and venues"):
        line = gr.Plot()
        venue_map = px.scatter_map(VEN, lat="lat", lon="lon", hover_name="venue", zoom=10.5,
                                   center={"lat": 48.87, "lon": 2.32}, map_style="open-street-map")
        venue_map.update_traces(marker={"size": 14, "color": "#d62728"})
        venue_map.update_layout(height=500, margin={"l": 0, "r": 0, "t": 0, "b": 0})
        page = venue_map.to_html(include_plotlyjs="cdn", default_height="500px")
        gr.HTML(f'<iframe srcdoc="{html.escape(page)}" width="100%" height="520" style="border:0"></iframe>')
    with gr.Tab("AI prediction"):
        ai_tab.build_ai_tab()
    ins, outs = [noc, sport, types], [k, donut, bar, world, sun, cont, age, age_violin, gen, line, who]
    for c in ins: c.change(overview, ins, outs)
    demo.load(overview, ins, outs)
    who.change(card, who, profile)

if __name__ == "__main__":
    import os
    port = os.getenv("PORT")  # set by Render
    demo.launch(
        server_name="0.0.0.0" if port else "127.0.0.1",
        server_port=int(port) if port else 7860,
    )