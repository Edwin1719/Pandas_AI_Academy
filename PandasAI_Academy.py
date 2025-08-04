"""
🚀 Streamlit PandasAI Dashboard - Versión Modular Optimizada
Combinación de análisis conversacional + visualizaciones avanzadas
Arquitectura completamente modular para máximo rendimiento
"""

import streamlit as st
import os
from dotenv import load_dotenv
import warnings
warnings.filterwarnings('ignore')

# Imports de módulos locales - Configuración
from config.settings import apply_page_config, apply_custom_css, show_header, MESSAGES, TAB_CONFIG
from utils.helpers import initialize_session_state, load_data_cached, show_performance_metrics

# Imports de módulos locales - Componentes
from components.chat_ai import render_chat_ai_tab
from components.pandas_tutor import render_pandas_tutor_tab
from components.guided_explorer import render_guided_explorer_tab
from components.data_cleaner import render_data_cleaner_tab
from components.drag_drop_visualizer import render_drag_drop_visualizer_tab
from components.ml_educator import render_ml_educator_tab

# Cargar variables de entorno
load_dotenv()

# Configuración inicial
apply_page_config()
apply_custom_css()
initialize_session_state()
show_header()

# Verificar API key
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    st.error(MESSAGES['no_api_key'])
    st.info(MESSAGES['api_key_solution'])
    st.stop()

# Verificar PandasAI (solo para mostrar información en sidebar)
try:
    import pandasai as pai
    st.sidebar.success("✅ PandasAI configurado")
    st.sidebar.write(f"**Versión:** {pai.__version__}")
except ImportError as e:
    st.error(f"❌ Error importando PandasAI: {e}")
    st.stop()

# ==================== SIDEBAR - CARGA DE DATOS ====================
st.sidebar.header("📁 Carga de Datos")
show_performance_metrics()  # Mostrar métricas de rendimiento

uploaded_file = st.sidebar.file_uploader(
    "Selecciona tu archivo",
    type=["csv", "xlsx"],
    help=MESSAGES['data_upload_help']
)

# ==================== LÓGICA PRINCIPAL DE LA APLICACIÓN ====================
if uploaded_file is not None:
    # Cargar archivo usando utilidades optimizadas
    try:
        df = load_data_cached(uploaded_file, uploaded_file.name)
        if df is None:
            st.error("❌ Error: Formato de archivo no soportado")
            st.stop()
        
        
        # Chat input global (aparece en todas las pestañas por limitación de Streamlit)
        # Solo funciona realmente en Chat IA
        user_query = st.chat_input("🤖 Solo funciona en pestaña Chat IA - Pregúntale algo a tu dataset...")
        
        # ==================== SISTEMA DE PESTAÑAS MODULAR ====================
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(TAB_CONFIG)
        
        # ==================== PESTAÑA 1: CHAT IA ====================
        with tab1:
            try:
                render_chat_ai_tab(df, OPENAI_API_KEY, uploaded_file.name, user_query)
            except Exception as e:
                st.error(f"❌ Error en Chat IA: {e}")
                st.info("💡 Verifica tu conexión y API key de OpenAI")
        
        # ==================== PESTAÑA 2: TUTOR DE PANDAS ====================
        with tab2:
            try:
                render_pandas_tutor_tab(df)
            except Exception as e:
                st.error(f"❌ Error en Tutor de Pandas: {e}")
                st.info("💡 Reporta este error si persiste")
        
        # ==================== PESTAÑA 3: EXPLORADOR GUIADO ====================
        with tab3:
            try:
                render_guided_explorer_tab(df)
            except Exception as e:
                st.error(f"❌ Error en Explorador Guiado: {e}")
                st.info("💡 Verifica que el dataset tenga datos válidos")
        
        # ==================== PESTAÑA 4: DATA CLEANER ====================
        with tab4:
            try:
                render_data_cleaner_tab(df)
            except Exception as e:
                st.error(f"❌ Error en Data Cleaner: {e}")
                st.info("💡 Verifica las dependencias de scikit-learn")
        
        # ==================== PESTAÑA 5: VISUALIZADOR DRAG & DROP ====================
        with tab5:
            try:
                render_drag_drop_visualizer_tab(df)
            except Exception as e:
                st.error(f"❌ Error en Visualizador D&D: {e}")
                st.info("💡 Instala PyGWalker: pip install pygwalker>=0.4.0")
        
        # ==================== PESTAÑA 6: ML EDUCATIVO ====================
        with tab6:
            try:
                render_ml_educator_tab(df)
            except Exception as e:
                st.error(f"❌ Error en ML Educativo: {e}")
                st.info("💡 Instala PyCaret: pip install pycaret>=3.2.0")
    
    except Exception as e:
        st.error(f"❌ Error cargando archivo: {e}")
        st.info("💡 Verifica que el archivo tenga el formato correcto")

else:
    # ==================== PANTALLA DE BIENVENIDA ====================
    st.markdown("""
    ## 🎓 Bienvenido a PandasAI Academy
    
    ### ¿Qué puedes hacer?
    
    **🤖 Chat IA:**
    - Conversa con tus datos usando lenguaje natural
    - Haz preguntas complejas sobre tu dataset
    - Obtén insights automáticos + código Python
    
    **👨‍🏫 Tutor de Pandas:**
    - Aprende múltiples formas de resolver problemas
    - Ejemplos prácticos con tus propios datos
    - Código ejecutable y explicaciones claras
    
    **🔍 Explorador Guiado:**
    - Análisis paso a paso de tus datos
    - Ejercicios interactivos con verificación
    - Insights automáticos mientras aprendes
    
    **🧹 Data Cleaner & Transformer:**
    - Limpieza avanzada de valores faltantes (7 métodos)
    - Detección y tratamiento de outliers automático
    - Transformaciones y encoding de variables
    - Feature engineering automático + validación
    - Export/Import de pipelines con código Python
    
    **🎨 Visualizador Drag & Drop:**
    - Crea gráficos arrastrando columnas
    - Interfaz tipo Tableau integrada
    - Exporta visualizaciones personalizadas
    
    **🤖 ML Educativo:**
    - Entrena modelos automáticamente
    - Compara múltiples algoritmos
    - Aprende con código generado
    
    ### 🚀 Para empezar:
    1. Carga tu archivo CSV o Excel en la barra lateral
    2. Explora las 5 pestañas educativas
    3. ¡Aprende Python mientras analizas tus datos!
    
    ---
    
    ### 📊 Arquitectura Modular
    Esta aplicación utiliza una **arquitectura completamente modular** con:
    - **Separación de responsabilidades** por componentes
    - **Carga optimizada** de dependencias
    - **Manejo robusto de errores** por módulo
    - **Máximo rendimiento** y escalabilidad
    """)