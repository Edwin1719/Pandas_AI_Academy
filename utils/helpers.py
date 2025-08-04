"""
Utilidades y funciones auxiliares para la aplicación
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import Optional, Dict, Any

def initialize_session_state():
    """Inicializar variables globales de session state"""
    if 'data_loaded' not in st.session_state:
        st.session_state.data_loaded = False
    if 'app_cache' not in st.session_state:
        st.session_state.app_cache = {}

def get_data_info(df: pd.DataFrame) -> Dict[str, Any]:
    """Obtener información básica del dataframe"""
    if df is None or df.empty:
        return {}
    
    return {
        'rows': len(df),
        'columns': len(df.columns),
        'memory_kb': df.memory_usage(deep=True).sum() / 1024,
        'numeric_cols': len(df.select_dtypes(include=[np.number]).columns),
        'categorical_cols': len(df.select_dtypes(include=['object']).columns),
        'date_cols': len(df.select_dtypes(include=['datetime']).columns),
        'bool_cols': len(df.select_dtypes(include=['bool']).columns),
        'missing_values': df.isnull().sum().sum(),
        'duplicates': df.duplicated().sum()
    }

@st.cache_data
def load_data_cached(file_data, file_name: str) -> Optional[pd.DataFrame]:
    """Cargar datos con cache"""
    try:
        if file_name.endswith('.csv'):
            return pd.read_csv(file_data)
        elif file_name.endswith(('.xlsx', '.xls')):
            return pd.read_excel(file_data)
        else:
            return None
    except Exception as e:
        st.error(f"Error cargando archivo: {e}")
        return None

def clear_app_cache():
    """Limpiar cache de la aplicación"""
    st.cache_data.clear()
    st.cache_resource.clear()
    if 'app_cache' in st.session_state:
        st.session_state.app_cache.clear()

def display_data_summary(df: pd.DataFrame, uploaded_file_name: str):
    """Mostrar resumen compacto de los datos"""
    if df is None or df.empty:
        return
    
    info = get_data_info(df)
    
    # Primera fila de información
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"<small><strong>📄 Archivo:</strong><br/>{uploaded_file_name.split('.')[0]}</small>", 
                   unsafe_allow_html=True)
    with col2:
        st.markdown(f"<small><strong>📊 Filas:</strong><br/>{info['rows']:,}</small>", 
                   unsafe_allow_html=True)
    with col3:
        st.markdown(f"<small><strong>📋 Columnas:</strong><br/>{info['columns']}</small>", 
                   unsafe_allow_html=True)
    with col4:
        st.markdown(f"<small><strong>💾 Memoria:</strong><br/>{info['memory_kb']:.1f} KB</small>", 
                   unsafe_allow_html=True)
    
    # Segunda fila - tipos de datos
    tipos_texto = f"Numéricas: {info['numeric_cols']} | Categóricas: {info['categorical_cols']} | Fechas: {info['date_cols']} | Booleanas: {info['bool_cols']}"
    st.info(f"**🔢 Tipos de datos:** {tipos_texto}")

def show_performance_metrics():
    """Mostrar métricas de rendimiento de la aplicación"""
    with st.sidebar.expander("⚡ Performance"):
        # Información básica de cache
        cache_status = "Activo" if hasattr(st, 'cache_data') else "No disponible"
        st.write(f"Estado del cache: {cache_status}")
        
        # Mostrar uso de session state
        if hasattr(st, 'session_state'):
            session_keys = len(st.session_state.keys()) if st.session_state else 0
            st.write(f"Variables en sesión: {session_keys}")
        
        if st.button("🗑️ Limpiar Cache"):
            clear_app_cache()
            st.success("Cache limpiado")
            st.rerun()

@st.cache_data(ttl=60)  # Cache por 1 minuto
def get_file_stats(df: pd.DataFrame) -> Dict[str, Any]:
    """Obtener estadísticas del archivo con cache"""
    if df is None or df.empty:
        return {}
    
    return {
        'shape': df.shape,
        'dtypes': df.dtypes.value_counts().to_dict(),
        'null_counts': df.isnull().sum().to_dict(),
        'memory_usage': df.memory_usage(deep=True).sum()
    }