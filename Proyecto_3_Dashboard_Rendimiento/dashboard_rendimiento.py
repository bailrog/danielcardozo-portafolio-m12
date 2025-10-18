import os, random, datetime as dt
import pandas as pd
import plotly.express as px

CSV = "metricas_equipo.csv"
if not os.path.exists(CSV):
    rows = []
    hoy = dt.date.today()
    for i in range(60):
        d = hoy - dt.timedelta(days=59-i)
        tickets = random.randint(20,60)
        sla = round(random.uniform(0.85, 0.99), 2)
        satisf = round(random.uniform(4.0, 5.0), 2)
        rows.append([d.isoformat(), tickets, sla, satisf])
    pd.DataFrame(rows, columns=["fecha","tickets_resueltos","sla","satisfaccion"]).to_csv(CSV, index=False)

df = pd.read_csv(CSV)
fig1 = px.line(df, x="fecha", y="tickets_resueltos", title="Tickets resueltos por día")
fig2 = px.line(df, x="fecha", y="sla", title="SLA diario")
fig3 = px.line(df, x="fecha", y="satisfaccion", title="Satisfacción (1-5)")

fig1.write_html("grafico_tickets.html")
fig2.write_html("grafico_sla.html")
fig3.write_html("grafico_satisfaccion.html")
print("Generado: grafico_tickets.html, grafico_sla.html, grafico_satisfaccion.html")
