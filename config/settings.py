"""
Configuraciones globales para PandasAI Academy
"""

import streamlit as st

# Configuración de página
PAGE_CONFIG = {
    "page_title": "🎓 PandasAI Academy",
    "page_icon": "🎓",
    "layout": "wide",
    "initial_sidebar_state": "expanded"
}

# Estilos CSS personalizados
CUSTOM_CSS = """
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ff6b6b;
    }
    .dashboard-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .stTab {
        font-weight: bold;
    }
    .performance-badge {
        background-color: #e8f5e8;
        color: #2d5d2d;
        padding: 0.2rem 0.5rem;
        border-radius: 0.3rem;
        font-size: 0.8rem;
    }
</style>
"""

# Configuración de tabs
TAB_CONFIG = [
    "🤖 Chat IA", 
    "👨‍🏫 Tutor de Pandas", 
    "🔍 Explorador Guiado",
    "🧹 Data Cleaner",
    "🎨 Visualizador D&D",
    "🤖 ML Educativo"
]

# Mensajes de la aplicación
MESSAGES = {
    'welcome_title': "🎓 PandasAI Academy",
    'welcome_subtitle': "Herramienta educativa para análisis de datos con IA",
    'no_api_key': "❌ Error: No se encontró la API key de OpenAI",
    'api_key_solution': "Solución: Crea un archivo .env con: OPENAI_API_KEY=tu_api_key_aqui",
    'pycaret_error': "📦 PyCaret no está instalado. Ejecuta: `pip install pycaret>=3.2.0`",
    'data_upload_help': "Formatos soportados: CSV, Excel"
}

# Configuración de caché
CACHE_CONFIG = {
    'data_ttl': 300,  # 5 minutos
    'model_ttl': 1800,  # 30 minutos
    'stats_ttl': 60     # 1 minuto
}

# Límites de la aplicación
LIMITS = {
    'max_file_size_mb': 200,
    'max_rows_for_ml': 10000,
    'min_rows_for_ml': 10,
    'max_quiz_questions': 25
}

def apply_page_config():
    """Aplicar configuración de página"""
    st.set_page_config(**PAGE_CONFIG)

def apply_custom_css():
    """Aplicar estilos CSS personalizados"""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

def show_header():
    """Mostrar header de la aplicación"""
    st.markdown(
        f'<div class="dashboard-header">'
        f'<h1>{MESSAGES["welcome_title"]}</h1>'
        f'<p>{MESSAGES["welcome_subtitle"]}</p>'
        f'</div>', 
        unsafe_allow_html=True
    )

def show_performance_badge(status: str = "normal"):
    """Mostrar badge de rendimiento"""
    if status == "optimized":
        st.markdown(
            '<span class="performance-badge">⚡ Optimizado</span>', 
            unsafe_allow_html=True
        )