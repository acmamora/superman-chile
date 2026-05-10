import streamlit as st
import pandas as pd
import requests
import time
from fpdf import FPDF

# Configuración móvil
st.set_page_config(page_title="Superman App", layout="centered", page_icon="🦸‍♂️")

# Estilo visual moderno
st.markdown("""
    <style>
    .stButton>button { width: 100%; border-radius: 20px; height: 3.5em; background-color: #3b82f6; color: white; font-weight: bold; border: none; }
    .product-card { background: white; padding: 15px; border-radius: 12px; border-left: 5px solid #3b82f6; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
    .price { font-size: 1.2em; font-weight: bold; color: #16a34a; }
    </style>
    """, unsafe_allow_html=True)

# Título y carga
st.title("🦸‍♂️ Superman Chile")
st.write("Tu asistente personal de ahorro.")

archivo = st.file_uploader("📂 Sube tu lista de Excel", type=['xlsx', 'csv'])

def buscar_lider(producto):
    url = "https://b2c-api.lider.cl/gateway/v1/search-suggestions/query/search"
    payload = {"query": producto, "pagination": {"limit": 1, "offset": 0}}
    try:
        r = requests.post(url, json=payload, timeout=5)
        item = r.json().get("prods", [])[0]
        return item.get("price", {}).get("sellPrice", 0), item.get("displayName", "")
    except:
        return 0, "No encontrado"

def generar_pdf(df_resultados, total):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(200, 10, "Lista de Compras - Superman Chile", ln=True, align='C')
    pdf.ln(10)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(130, 10, "Producto", 1)
    pdf.cell(60, 10, "Precio Lider", 1)
    pdf.ln()
    pdf.set_font("Arial", "", 12)
    for _, row in df_resultados.iterrows():
        pdf.cell(130, 10, str(row['Encontrado'])[:40], 1)
        pdf.cell(60, 10, f"${row['Precio']:,.0f}", 1)
        pdf.ln()
    pdf.ln(5)
    pdf.set_font("Arial", "B", 14)
    pdf.cell(200, 10, f"TOTAL ESTIMADO: ${total:,.0f}", ln=True, align='R')
    return pdf.output(dest='S').encode('latin-1')

if archivo:
    df_input = pd.read_csv(archivo) if archivo.name.endswith('.csv') else pd.read_excel(archivo)
    col_name = df_input.columns[0]
    
    if st.button("🔍 COMPARAR PRECIOS AHORA"):
        res_list = []
        total = 0
        progreso = st.progress(0)
        
        for i, row in df_input.iterrows():
            prod = row[col_name]
            precio, nombre_real = buscar_lider(prod)
            res_list.append({"Original": prod, "Encontrado": nombre_real, "Precio": precio})
            total += precio
            
            # Mostrar tarjeta en la App
            st.markdown(f"""
            <div class="product-card">
                <small>{prod}</small><br>
                <strong>{nombre_real}</strong><br>
                <span class="price">${precio:,.0f}</span>
            </div>
            """, unsafe_allow_html=True)
            progreso.progress((i + 1) / len(df_input))
            time.sleep(0.2)
        
        df_final = pd.DataFrame(res_list)
        st.metric("TOTAL LIDER", f"${total:,.0f}")
        
        # Botón para descargar PDF
        pdf_data = generar_pdf(df_final, total)
        st.download_button(
            label="📄 Descargar Lista en PDF",
            data=pdf_data,
            file_name="lista_compras_superman.pdf",
            mime="application/pdf"
        )
else:
    st.info("Sube tu Excel para generar la lista con precios reales.")
