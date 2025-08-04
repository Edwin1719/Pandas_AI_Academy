"""
🎨 Visualizador Drag & Drop - Módulo para visualizaciones interactivas
Funcionalidades:
- Interfaz drag & drop tipo Tableau
- Integración con PyGWalker
- Tips educativos para el usuario
- Manejo de errores y fallbacks
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import Optional

class DragDropVisualizer:
    """Clase principal para el módulo Visualizador Drag & Drop"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.pygwalker_available = self._check_pygwalker_availability()
    
    def _check_pygwalker_availability(self) -> bool:
        """Verificar si PyGWalker está disponible"""
        try:
            import pygwalker as pyg
            return True
        except ImportError:
            return False
    
    def render_pygwalker_interface(self):
        """Renderizar interfaz de PyGWalker"""
        try:
            import pygwalker as pyg
            import streamlit.components.v1 as components
            
            # Configurar PyGWalker con altura optimizada
            pyg_html = pyg.walk(
                self.df, 
                return_html=True,
                use_preview=True
            )
            
            # Mostrar el componente con altura fija
            components.html(pyg_html, height=600, scrolling=True)
            
            return True
            
        except ImportError:
            return False
        except Exception as e:
            st.error(f"❌ Error en el visualizador: {e}")
            return False
    
    def render_educational_tips(self):
        """Renderizar tips educativos"""
        with st.expander("💡 Tips para usar el visualizador"):
            st.markdown("""
            **🎯 Guía Rápida de Uso:**
            
            **Crear Gráficos:**
            - **Arrastra** columnas numéricas al área Y para crear gráficos
            - **Arrastra** columnas categóricas al área X para agrupar
            - **Cambia el tipo** de gráfico en el menú superior
            
            **Filtrar y Explorar:**
            - **Filtra datos** usando los controles laterales
            - **Zoom** y navega por los gráficos interactivos
            - **Selecciona** puntos específicos para análisis detallado
            
            **Exportar Resultados:**
            - **Exporta** tus visualizaciones con el botón de descarga
            - **Guarda** configuraciones para reutilizar análisis
            - **Comparte** insights con código generado automáticamente
            
            **🔥 Funciones Avanzadas:**
            - **Combina** múltiples variables en un gráfico
            - **Crea facetas** para comparar subgrupos
            - **Personaliza** colores y estilos según tus necesidades
            """)
    
    def render_fallback_interface(self):
        """Renderizar interfaz de respaldo cuando PyGWalker no está disponible"""
        st.error("📦 PyGWalker no está instalado. Ejecuta: `pip install pygwalker>=0.4.0`")
        
        st.markdown("### 🔄 Alternativas disponibles:")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info("""
            **💡 Mientras tanto puedes:**
            - Usar el **Chat IA** para crear visualizaciones básicas
            - Pedir gráficos específicos con comandos como:
              - "Crea un gráfico de barras de [columna]"
              - "Muestra la correlación entre variables"
              - "Haz un histograma de [columna]"
            """)
        
        with col2:
            st.info("""
            **🚀 Para instalación completa:**
            ```bash
            pip install pygwalker>=0.4.0
            pip install streamlit-components
            ```
            
            **🔄 Luego recarga la aplicación**
            """)
        
        # Mostrar algunas visualizaciones básicas como ejemplo
        self._render_basic_visualizations()
    
    def _render_basic_visualizations(self):
        """Renderizar visualizaciones básicas como ejemplo"""
        import plotly.express as px
        import numpy as np
        
        st.markdown("### 📊 Visualizaciones Básicas Disponibles")
        
        # Obtener columnas numéricas y categóricas
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = self.df.select_dtypes(include=['object']).columns.tolist()
        
        if len(numeric_cols) > 0:
            st.subheader("📈 Ejemplo: Histograma")
            selected_num_col = st.selectbox("Selecciona columna numérica:", numeric_cols, key="hist_col")
            
            if selected_num_col:
                fig = px.histogram(self.df, x=selected_num_col, 
                                 title=f'Distribución de {selected_num_col}',
                                 nbins=30)
                st.plotly_chart(fig, use_container_width=True)
                
                # Mostrar código
                with st.expander("🐍 Ver código generado"):
                    st.code(f"""
import plotly.express as px

fig = px.histogram(df, x='{selected_num_col}', 
                  title='Distribución de {selected_num_col}',
                  nbins=30)
fig.show()
                    """, language='python')
        
        if len(numeric_cols) >= 2:
            st.subheader("🔗 Ejemplo: Gráfico de Dispersión")
            col1, col2 = st.columns(2)
            
            with col1:
                x_col = st.selectbox("Eje X:", numeric_cols, key="scatter_x")
            with col2:
                y_col = st.selectbox("Eje Y:", numeric_cols, key="scatter_y", index=1 if len(numeric_cols) > 1 else 0)
            
            if x_col and y_col and x_col != y_col:
                # Agregar color categórico si está disponible
                color_col = None
                if len(categorical_cols) > 0:
                    color_col = categorical_cols[0]
                
                fig = px.scatter(self.df, x=x_col, y=y_col, 
                               color=color_col if color_col else None,
                               title=f'{y_col} vs {x_col}')
                st.plotly_chart(fig, use_container_width=True)
                
                # Mostrar código
                with st.expander("🐍 Ver código generado"):
                    color_param = f", color='{color_col}'" if color_col else ""
                    st.code(f"""
import plotly.express as px

fig = px.scatter(df, x='{x_col}', y='{y_col}'{color_param},
                title='{y_col} vs {x_col}')
fig.show()
                    """, language='python')
        
        if len(categorical_cols) > 0 and len(numeric_cols) > 0:
            st.subheader("📊 Ejemplo: Gráfico de Barras")
            col1, col2 = st.columns(2)
            
            with col1:
                cat_col = st.selectbox("Categoría:", categorical_cols, key="bar_cat")
            with col2:
                num_col = st.selectbox("Valor numérico:", numeric_cols, key="bar_num")
            
            if cat_col and num_col:
                # Agrupar datos
                grouped_data = self.df.groupby(cat_col)[num_col].sum().reset_index()
                
                fig = px.bar(grouped_data, x=cat_col, y=num_col,
                           title=f'{num_col} por {cat_col}')
                st.plotly_chart(fig, use_container_width=True)
                
                # Mostrar código
                with st.expander("🐍 Ver código generado"):
                    st.code(f"""
import plotly.express as px

# Agrupar datos
grouped_data = df.groupby('{cat_col}')['{num_col}'].sum().reset_index()

fig = px.bar(grouped_data, x='{cat_col}', y='{num_col}',
            title='{num_col} por {cat_col}')
fig.show()
                    """, language='python')
    
    def render_data_overview(self):
        """Renderizar overview de los datos para el visualizador"""
        st.markdown("### 📋 Datos Disponibles para Visualización")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("📄 Filas", f"{len(self.df):,}")
        with col2:
            st.metric("📋 Columnas", len(self.df.columns))
        with col3:
            numeric_count = len(self.df.select_dtypes(include=[np.number]).columns)
            st.metric("🔢 Numéricas", numeric_count)
        
        # Mostrar resumen de columnas
        if st.checkbox("🔍 Ver resumen de columnas"):
            col_info = []
            for col in self.df.columns:
                dtype = str(self.df[col].dtype)
                unique_vals = self.df[col].nunique()
                missing_pct = (self.df[col].isnull().sum() / len(self.df)) * 100
                
                col_info.append({
                    'Columna': col,
                    'Tipo': dtype,
                    'Únicos': unique_vals,
                    '% Faltantes': f"{missing_pct:.1f}%"
                })
            
            col_df = pd.DataFrame(col_info)
            st.dataframe(col_df, use_container_width=True)
    
    def render_performance_info(self):
        """Renderizar información de rendimiento"""
        if len(self.df) > 10000:
            st.warning(f"""
            ⚠️ **Dataset Grande Detectado** ({len(self.df):,} filas)
            
            **Recomendaciones para mejor rendimiento:**
            - El visualizador puede tardar más en cargar
            - Considera filtrar datos antes de visualizar
            - Para datasets >100k filas, usa muestreo estadístico
            """)
        elif len(self.df) > 50000:
            st.info(f"""
            ℹ️ **Dataset Mediano** ({len(self.df):,} filas)
            
            El visualizador funcionará bien, pero puede tomar unos segundos en cargar.
            """)
        else:
            st.success(f"""
            ✅ **Tamaño Óptimo** ({len(self.df):,} filas)
            
            El visualizador debería funcionar de manera fluida.
            """)
    
    def render(self):
        """Método principal para renderizar la pestaña Visualizador D&D"""
        st.header("🎨 Visualizador Drag & Drop")
        
        st.markdown("""
        **Crea visualizaciones interactivas arrastrando y soltando columnas.**
        Esta herramienta te permite explorar tus datos de forma visual e intuitiva.
        """)
        
        # Renderizar overview de datos
        self.render_data_overview()
        
        # Renderizar información de rendimiento
        self.render_performance_info()
        
        # Renderizar interfaz principal
        if self.pygwalker_available:
            success = self.render_pygwalker_interface()
            if success:
                # Renderizar tips educativos
                self.render_educational_tips()
            else:
                st.info("💡 Intenta recargar la página o usar el Chat IA para visualizaciones.")
        else:
            # Renderizar interfaz de respaldo
            self.render_fallback_interface()

# Función principal para usar desde la aplicación principal
def render_drag_drop_visualizer_tab(df: pd.DataFrame):
    """Función principal para renderizar la pestaña Visualizador D&D"""
    if df is None or df.empty:
        st.error("❌ No hay datos cargados para el Visualizador D&D")
        return
    
    # Crear instancia del Visualizador D&D
    visualizer = DragDropVisualizer(df)
    
    # Renderizar la pestaña
    visualizer.render()