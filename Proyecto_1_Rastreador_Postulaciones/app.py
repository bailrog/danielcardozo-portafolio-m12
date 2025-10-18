import os
import datetime as dt
import pandas as pd
import streamlit as st

CSV_FILE = "postulaciones.csv"

st.set_page_config(page_title="Rastreador de Postulaciones", page_icon="📌", layout="centered")
st.title("📌 Rastreador de Postulaciones (LinkedIn)")
st.write("Registra postulaciones, filtra por fechas y descarga el historial en CSV.")

def es_linkedin(url: str) -> bool:
    if not isinstance(url, str):
        return False
    return url.strip().lower().startswith("https://www.linkedin.com/")

def cargar_csv(ruta: str) -> pd.DataFrame:
    if os.path.exists(ruta):
        try:
            df = pd.read_csv(ruta)
            if "fecha" in df.columns:
                df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce").dt.date
            return df
        except Exception:
            pass
    return pd.DataFrame(columns=["fecha","empresa","cargo","linkedin_url","enviado","notas"])

def guardar_csv(df: pd.DataFrame, ruta: str):
    df2 = df.copy()
    if "fecha" in df2.columns:
        df2["fecha"] = pd.to_datetime(df2["fecha"], errors="coerce").dt.strftime("%Y-%m-%d")
    df2.to_csv(ruta, index=False)

df = cargar_csv(CSV_FILE)

st.subheader("➕ Agregar nueva postulación")
with st.form("form", clear_on_submit=True):
    c1, c2 = st.columns(2)
    with c1:
        fecha = st.date_input("Fecha", value=dt.date.today())
        empresa = st.text_input("Empresa")
        enviado = st.selectbox("¿Enviaste la postulación?", ["No","Sí"])
    with c2:
        cargo = st.text_input("Cargo")
        linkedin_url = st.text_input("Enlace de LinkedIn", placeholder="https://www.linkedin.com/jobs/...")
        notas = st.text_area("Notas (opcional)")
    ok = st.form_submit_button("Guardar")
    if ok:
        errores = []
        if not empresa.strip():
            errores.append("• Empresa es obligatoria.")
        if not cargo.strip():
            errores.append("• Cargo es obligatorio.")
        if not es_linkedin(linkedin_url):
            errores.append("• El enlace debe comenzar por https://www.linkedin.com/")
        if errores:
            st.error("\n".join(errores))
        else:
            nuevo = {
                "fecha": fecha, "empresa": empresa.strip(), "cargo": cargo.strip(),
                "linkedin_url": linkedin_url.strip(), "enviado": 1 if enviado=="Sí" else 0, "notas": notas.strip()
            }
            df = pd.concat([df, pd.DataFrame([nuevo])], ignore_index=True)
            guardar_csv(df, CSV_FILE)
            st.success("Postulación guardada.")

st.divider()
st.subheader("🔎 Filtros")
hoy = dt.date.today()
f1 = st.date_input("Desde", value=hoy - dt.timedelta(days=30))
f2 = st.date_input("Hasta", value=hoy)

if f1 > f2:
    st.warning("El rango de fechas no es válido.")
    df_f = df.copy()
else:
    df_f = df[(pd.to_datetime(df["fecha"], errors="coerce").dt.date >= f1) &
              (pd.to_datetime(df["fecha"], errors="coerce").dt.date <= f2)].copy()

total = len(df_f)
enviadas = int(df_f["enviado"].sum()) if "enviado" in df_f.columns else 0
no_enviadas = total - enviadas
c1, c2, c3 = st.columns(3)
c1.metric("Registros", total); c2.metric("Enviadas", enviadas); c3.metric("No enviadas", no_enviadas)

if total == 0:
    st.info("No hay registros en el rango seleccionado.")
else:
    tabla = df_f.copy()
    if "enviado" in tabla.columns:
        tabla["enviado"] = tabla["enviado"].map({1:"Sí",0:"No"})
    st.dataframe(tabla.sort_values(by="fecha", ascending=False), use_container_width=True, hide_index=True)
    st.download_button("⬇️ Descargar CSV filtrado", data=tabla.to_csv(index=False).encode("utf-8"),
                       file_name=f"postulaciones_{f1}_a_{f2}.csv", mime="text/csv")
