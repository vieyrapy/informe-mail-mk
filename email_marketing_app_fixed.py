import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import pandas as pd
import base64
from io import BytesIO
import weasyprint

# Configuración de la página
st.set_page_config(
    page_title="Informe Email Marketing",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado para mejorar la apariencia
st.markdown("""
<style>
    .main-header {
        text-align: center;
        color: #2E86AB;
        font-size: 2.5rem;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #2E86AB;
        margin: 0.5rem 0;
    }
    .sidebar-section {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .export-button {
        background-color: #28a745;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 5px;
        border: none;
        cursor: pointer;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Inicializar session state
if 'campaigns' not in st.session_state:
    st.session_state.campaigns = []
if 'company_name' not in st.session_state:
    st.session_state.company_name = ""
if 'logo_url' not in st.session_state:
    st.session_state.logo_url = ""
if 'primary_color' not in st.session_state:
    st.session_state.primary_color = "#2E86AB"
if 'selected_months' not in st.session_state:
    st.session_state.selected_months = []
if 'observations' not in st.session_state:
    st.session_state.observations = ""

# Función para generar PDF
def generate_pdf_report():
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; }}
            .header {{ text-align: center; margin-bottom: 30px; }}
            .company-name {{ color: {st.session_state.primary_color}; font-size: 24px; font-weight: bold; }}
            .report-title {{ font-size: 20px; margin: 10px 0; }}
            .section {{ margin: 20px 0; }}
            .metric {{ display: inline-block; margin: 10px; padding: 15px; background-color: #f0f2f6; border-radius: 5px; }}
            .campaign-table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
            .campaign-table th, .campaign-table td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            .campaign-table th {{ background-color: {st.session_state.primary_color}; color: white; }}
        </style>
    </head>
    <body>
        <div class="header">
            <div class="company-name">{st.session_state.company_name or 'Empresa'}</div>
            <div class="report-title">Informe Interactivo de Email Marketing</div>
            <div>Fecha: {datetime.now().strftime('%d/%m/%Y')}</div>
        </div>
        
        <div class="section">
            <h2>Resumen del Período</h2>
            <div class="metric">Campañas Enviadas: {len(st.session_state.campaigns)}</div>
            <div class="metric">Emails Enviados: {sum(camp['accepted'] + camp['omitted'] for camp in st.session_state.campaigns)}</div>
            <div class="metric">Emails Aceptados: {sum(camp['accepted'] for camp in st.session_state.campaigns)}</div>
            <div class="metric">Tasa de Aceptación: {(sum(camp['accepted'] for camp in st.session_state.campaigns) / max(sum(camp['accepted'] + camp['omitted'] for camp in st.session_state.campaigns), 1) * 100):.2f}%</div>
        </div>
        
        <div class="section">
            <h2>Datos Detallados de Campañas</h2>
            <table class="campaign-table">
                <tr>
                    <th>Fecha</th>
                    <th>Asunto</th>
                    <th>Aceptados</th>
                    <th>Omitidos</th>
                    <th>Total</th>
                    <th>Tasa de Aceptación</th>
                </tr>
    """
    
    for campaign in st.session_state.campaigns:
        total = campaign['accepted'] + campaign['omitted']
        acceptance_rate = (campaign['accepted'] / max(total, 1)) * 100
        html_content += f"""
                <tr>
                    <td>{campaign['date']}</td>
                    <td>{campaign['subject']}</td>
                    <td>{campaign['accepted']}</td>
                    <td>{campaign['omitted']}</td>
                    <td>{total}</td>
                    <td>{acceptance_rate:.2f}%</td>
                </tr>
        """
    
    html_content += f"""
            </table>
        </div>
        
        <div class="section">
            <h2>Observaciones</h2>
            <p>{st.session_state.observations or 'Sin observaciones registradas.'}</p>
        </div>
    </body>
    </html>
    """
    
    # Generar PDF
    pdf_bytes = weasyprint.HTML(string=html_content).write_pdf()
    return pdf_bytes

# Sidebar para configuración
with st.sidebar:
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.header("🎨 Opciones de Visualización")
    
    st.subheader("Personalizar Informe")
    st.session_state.company_name = st.text_input("Nombre de la empresa", value=st.session_state.company_name)
    st.session_state.logo_url = st.text_input("URL del logo de la empresa", value=st.session_state.logo_url)
    st.session_state.primary_color = st.color_picker("Selecciona un color principal", value=st.session_state.primary_color)
    
    # Selector de meses
    months = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", 
              "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
    st.session_state.selected_months = st.multiselect("Selecciona el(los) mes(es):", months, default=st.session_state.selected_months)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Sección para agregar campañas
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.header("📊 Agregar Nueva Campaña")
    
    with st.form("campaign_form", clear_on_submit=True):
        date = st.date_input("Fecha", value=datetime.now())
        subject = st.text_input("Asunto")
        accepted = st.number_input("Aceptados", min_value=0, value=0, step=1)
        omitted = st.number_input("Omitidos", min_value=0, value=0, step=1)
        
        submitted = st.form_submit_button("➕ Agregar Campaña", use_container_width=True)
        
        if submitted and subject:
            new_campaign = {
                'date': date.strftime('%Y/%m/%d'),
                'subject': subject,
                'accepted': accepted,
                'omitted': omitted
            }
            st.session_state.campaigns.append(new_campaign)
            st.success(f"Campaña '{subject}' agregada exitosamente!")
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Botón de exportación a PDF
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.header("📄 Exportar Informe")
    
    if st.button("🔽 Descargar PDF", use_container_width=True):
        if st.session_state.campaigns:
            try:
                pdf_bytes = generate_pdf_report()
                st.download_button(
                    label="📥 Descargar Informe PDF",
                    data=pdf_bytes,
                    file_name=f"informe_email_marketing_{datetime.now().strftime('%Y%m%d')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
                st.success("¡PDF generado exitosamente!")
            except Exception as e:
                st.error(f"Error al generar PDF: {str(e)}")
        else:
            st.warning("Agrega al menos una campaña para generar el informe.")
    
    st.markdown('</div>', unsafe_allow_html=True)

# Contenido principal
# Header con logo
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    if st.session_state.logo_url:
        st.image(st.session_state.logo_url, width=200)
    else:
        st.markdown("### 📧 MPG")

st.markdown(f'<h1 class="main-header">Informe Interactivo de Email Marketing</h1>', unsafe_allow_html=True)

if st.session_state.company_name:
    st.markdown(f'<h3 style="text-align: center; color: {st.session_state.primary_color};">{st.session_state.company_name}</h3>', unsafe_allow_html=True)

# Métricas principales
st.header("📈 Resumen del Período")

if st.session_state.campaigns:
    total_campaigns = len(st.session_state.campaigns)
    total_emails = sum(camp['accepted'] + camp['omitted'] for camp in st.session_state.campaigns)
    total_accepted = sum(camp['accepted'] for camp in st.session_state.campaigns)
    acceptance_rate = (total_accepted / max(total_emails, 1)) * 100
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Campañas Enviadas", total_campaigns)
    with col2:
        st.metric("Emails Enviados", total_emails)
    with col3:
        st.metric("Emails Aceptados", total_accepted)
    with col4:
        st.metric("Tasa de Aceptación", f"{acceptance_rate:.2f}%")
else:
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Campañas Enviadas", 0)
    with col2:
        st.metric("Emails Enviados", 0)
    with col3:
        st.metric("Emails Aceptados", 0)
    with col4:
        st.metric("Tasa de Aceptación", "0.00%")

# Gráfico de análisis
st.header("📊 Análisis de Campañas")

if st.session_state.campaigns:
    # Crear DataFrame para el gráfico
    df = pd.DataFrame(st.session_state.campaigns)
    df['total'] = df['accepted'] + df['omitted']
    df['acceptance_rate'] = (df['accepted'] / df['total']) * 100
    
    # Gráfico de barras comparativo
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Aceptados',
        x=df['subject'],
        y=df['accepted'],
        marker_color='#28a745'
    ))
    
    fig.add_trace(go.Bar(
        name='Omitidos',
        x=df['subject'],
        y=df['omitted'],
        marker_color='#dc3545'
    ))
    
    fig.update_layout(
        title="Comparación de Emails Aceptados vs Omitidos por Campaña",
        xaxis_title="Campaña",
        yaxis_title="Número de Emails",
        barmode='group',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Tabla de datos detallados
    st.header("📋 Datos Detallados de Campañas")
    
    # Preparar datos para la tabla
    table_data = []
    for campaign in st.session_state.campaigns:
        total = campaign['accepted'] + campaign['omitted']
        acceptance_rate = (campaign['accepted'] / max(total, 1)) * 100
        table_data.append({
            'Fecha': campaign['date'],
            'Asunto': campaign['subject'],
            'Aceptados': campaign['accepted'],
            'Omitidos': campaign['omitted'],
            'Total': total,
            'Tasa de Aceptación (%)': f"{acceptance_rate:.2f}%"
        })
    
    df_table = pd.DataFrame(table_data)
    st.dataframe(df_table, use_container_width=True)
    
else:
    st.info("Agrega datos de una campaña para ver el gráfico.")

# Sección de observaciones
st.header("📝 Observaciones")
st.session_state.observations = st.text_area(
    "Escribe aquí las observaciones para el reporte actual:",
    value=st.session_state.observations,
    height=150
)

# Footer
st.markdown("---")
st.markdown("*Informe generado automáticamente - Email Marketing Dashboard*")

