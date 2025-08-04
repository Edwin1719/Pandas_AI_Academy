"""
🤖 Chat IA - Módulo para análisis conversacional con PandasAI
Funcionalidades:
- Análisis conversacional con IA
- Configuración automática de PandasAI
- Procesamiento de respuestas múltiples
- Visualizaciones automáticas
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os
from typing import Optional

class ChatAI:
    """Clase principal para el módulo Chat IA"""
    
    def __init__(self, df: pd.DataFrame, api_key: str):
        self.df = df
        self.api_key = api_key
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Inicializar variables de session state para Chat IA"""
        if 'smart_df' not in st.session_state:
            st.session_state['smart_df'] = None
        if 'ejemplo_seleccionado' not in st.session_state:
            st.session_state['ejemplo_seleccionado'] = None
    
    def setup_pandasai(self):
        """Configurar PandasAI con manejo de errores"""
        if st.session_state['smart_df'] is None:
            with st.spinner("🔧 Configurando IA..."):
                try:
                    import pandasai as pai
                    from pandasai.llm.openai import OpenAI
                    from pandasai import SmartDataframe
                    
                    llm = OpenAI(
                        model="gpt-3.5-turbo",
                        temperature=0,
                        api_token=self.api_key
                    )
                    smart_df = SmartDataframe(self.df, config={"llm": llm})
                    st.session_state['smart_df'] = smart_df
                    return True
                except Exception as e:
                    st.error(f"❌ Error: {e}")
                    return False
        return True
    
    def render_data_info(self, uploaded_file_name: str):
        """Renderizar información del dataset"""
        from utils.helpers import display_data_summary
        
        st.subheader("ℹ️ Información del Dataset")
        display_data_summary(self.df, uploaded_file_name)
        
        # Vista previa de datos
        st.subheader("📋 Vista Previa de Datos")
        st.dataframe(self.df.head(5), use_container_width=True)
    
    def render_example_questions(self):
        """Renderizar ejemplos de preguntas"""
        st.subheader("💡 Ejemplos de preguntas")
        ejemplos = [
            "¿Cuáles son las estadísticas básicas del dataset?",
            "Muestra los 10 valores más altos de [columna]",
            "Crea un gráfico de barras de [columna]",
            "¿Hay valores faltantes en los datos?",
            "Muestra la correlación entre variables numéricas",
            "Haz un análisis de tendencias temporales"
        ]
        
        col1, col2, col3 = st.columns(3)
        for i, ejemplo in enumerate(ejemplos):
            with [col1, col2, col3][i % 3]:
                if st.button(ejemplo, key=f"ejemplo_{i}"):
                    st.session_state['ejemplo_seleccionado'] = ejemplo
        
        # Mostrar ejemplo seleccionado
        if st.session_state['ejemplo_seleccionado']:
            st.info(f"💡 Ejemplo seleccionado: {st.session_state['ejemplo_seleccionado']}")
            st.write("👆 Usa este ejemplo en el chat de abajo")
    
    def process_response(self, response):
        """Procesar y mostrar respuesta de PandasAI"""
        if isinstance(response, pd.DataFrame):
            return self._process_dataframe_response(response)
        elif isinstance(response, str) and response.endswith(('.png', '.jpg', '.jpeg')):
            return self._process_image_response(response)
        else:
            return self._process_text_response(response)
    
    def _process_dataframe_response(self, response):
        """Procesar respuesta tipo DataFrame"""
        tabResultado, tabCodigo = st.tabs(["📊 Resultado", "🐍 Código"])
        
        with tabResultado:
            st.dataframe(response, use_container_width=True)
            
            # Crear visualización automática si es posible
            if len(response.columns) >= 2:
                fig = px.bar(response.head(20), 
                           x=response.columns[0], 
                           y=response.columns[1],
                           title="Visualización Interactiva")
                st.plotly_chart(fig, use_container_width=True)
        
        with tabCodigo:
            self._show_generated_code()
    
    def _process_image_response(self, response):
        """Procesar respuesta tipo imagen"""
        tabResultado, tabCodigo = st.tabs(["📊 Resultado", "🐍 Código"])
        
        with tabResultado:
            if os.path.exists(response):
                st.image(response)
                # Limpiar archivo temporal
                try:
                    os.remove(response)
                except:
                    pass
            else:
                st.write(response)
        
        with tabCodigo:
            self._show_generated_code()
    
    def _process_text_response(self, response):
        """Procesar respuesta tipo texto"""
        tabResultado, tabCodigo = st.tabs(["📊 Resultado", "🐍 Código"])
        
        with tabResultado:
            st.write(response)
        
        with tabCodigo:
            self._show_generated_code()
    
    def _show_generated_code(self):
        """Mostrar código generado por PandasAI"""
        try:
            smart_df = st.session_state['smart_df']
            if hasattr(smart_df, 'last_code_generated'):
                st.code(smart_df.last_code_generated, language='python')
            elif hasattr(smart_df, '_last_code_generated'):
                st.code(smart_df._last_code_generated, language='python')
            else:
                st.code("# Código no disponible en esta versión", language='python')
        except:
            st.code("# Código no disponible", language='python')
    
    def process_user_query(self, user_query: str):
        """Procesar consulta del usuario"""
        if not user_query:
            return
        
        # Mostrar pregunta
        with st.chat_message("user"):
            st.write(user_query)
        
        # Respuesta de la IA
        with st.chat_message("assistant"):
            try:
                with st.spinner("🧠 Analizando..."):
                    response = st.session_state['smart_df'].chat(user_query)
                    self.process_response(response)
            except Exception as e:
                st.error(f"❌ Error: {e}")
    
    def render(self, uploaded_file_name: str, user_query: Optional[str] = None):
        """Método principal para renderizar la pestaña Chat IA"""
        st.header("🤖 Análisis Conversacional con IA")
        
        # Renderizar información del dataset
        self.render_data_info(uploaded_file_name)
        
        # Configurar PandasAI
        if not self.setup_pandasai():
            return
        
        # Renderizar ejemplos de preguntas
        self.render_example_questions()
        
        # Procesar consulta si existe (viene del chat_input externo)
        if user_query:
            self.process_user_query(user_query)

# Función principal para usar desde la aplicación principal
def render_chat_ai_tab(df: pd.DataFrame, api_key: str, uploaded_file_name: str, user_query: Optional[str] = None):
    """Función principal para renderizar la pestaña Chat IA"""
    if df is None or df.empty:
        st.error("❌ No hay datos cargados para el Chat IA")
        return
    
    if not api_key:
        st.error("❌ API key de OpenAI no disponible")
        return
    
    # Crear instancia del Chat IA
    chat_ai = ChatAI(df, api_key)
    
    # Renderizar la pestaña
    chat_ai.render(uploaded_file_name, user_query)