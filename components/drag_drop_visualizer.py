"""
🧠 Data Viewer Inteligente - Visualizador compatible con PandasAI
Funcionalidades:
- Detección automática de tipos de datos (SmartDataFrame, DataFrame, etc.)
- Conversión inteligente para evitar conflictos con PandasAI
- Visualizaciones nativas de Streamlit (sin dependencias pesadas)
- Fallback automático si hay errores
- Interfaz simple pero poderosa
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import Optional, Tuple, Any, Dict, List

class SmartDataViewer:
    """Visualizador inteligente que maneja cualquier tipo de datos de PandasAI"""
    
    def __init__(self, data: Any):
        self.original_data = data
        self.df, self.data_type = self._detect_and_convert_data(data)
        self.plotly_available = self._check_plotly_availability()
        
    def _check_plotly_availability(self) -> bool:
        """Verificar si Plotly está disponible"""
        try:
            import plotly.express as px
            return True
        except ImportError:
            return False
    
    def _detect_and_convert_data(self, data: Any) -> Tuple[pd.DataFrame, str]:
        """Detecta el tipo de datos y los convierte a DataFrame estándar"""
        try:
            # SmartDataFrame de PandasAI
            if hasattr(data, 'to_pandas'):
                return data.to_pandas(), "SmartDataFrame"
            
            # DataFrame de PandasAI con método to_dataframe
            elif hasattr(data, 'to_dataframe'):
                return data.to_dataframe(), "PandasAI DataFrame"
            
            # DataFrame normal de Pandas
            elif isinstance(data, pd.DataFrame):
                return data.copy(), "Standard DataFrame"
            
            # Lista de diccionarios
            elif isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
                return pd.DataFrame(data), "List of Dictionaries"
            
            # Array de NumPy
            elif isinstance(data, np.ndarray):
                return pd.DataFrame(data), "NumPy Array"
            
            # Datos primitivos (intentar convertir)
            else:
                return pd.DataFrame(data), "Generic Data"
                
        except Exception as e:
            st.error(f"❌ Error convirtiendo datos: {e}")
            # Último recurso: crear DataFrame vacío
            return pd.DataFrame(), "Conversion Failed"
    
    def render_data_summary(self):
        """Renderizar resumen de los datos detectados"""
        st.markdown("### 📊 Información de los Datos")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("📄 Filas", f"{len(self.df):,}")
        with col2:
            st.metric("📋 Columnas", len(self.df.columns))
        with col3:
            numeric_count = len(self.df.select_dtypes(include=[np.number]).columns)
            st.metric("🔢 Numéricas", numeric_count)
        with col4:
            st.metric("🏷️ Tipo Detectado", self.data_type.replace("DataFrame", "DF"))
        
        # Información adicional si hay problemas
        if self.data_type == "Conversion Failed":
            st.error("❌ No se pudieron procesar los datos correctamente")
            return False
        elif len(self.df) == 0:
            st.warning("⚠️ No hay datos para visualizar")
            return False
        
        return True
    
    def render_quick_insights(self):
        """Renderizar insights rápidos de los datos"""
        if len(self.df) == 0:
            return
            
        with st.expander("🔍 Insights Rápidos"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**📈 Columnas Numéricas:**")
                numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
                if numeric_cols:
                    for col in numeric_cols[:5]:  # Mostrar máximo 5
                        mean_val = self.df[col].mean()
                        st.write(f"• {col}: Promedio = {mean_val:.2f}")
                else:
                    st.write("No hay columnas numéricas")
            
            with col2:
                st.markdown("**🏷️ Columnas Categóricas:**")
                cat_cols = self.df.select_dtypes(include=['object']).columns.tolist()
                if cat_cols:
                    for col in cat_cols[:5]:  # Mostrar máximo 5
                        unique_count = self.df[col].nunique()
                        st.write(f"• {col}: {unique_count} valores únicos")
                else:
                    st.write("No hay columnas categóricas")
    
    def render_predefined_queries(self):
        """Renderizar queries predefinidas basadas en los datos"""
        st.markdown("### 🎯 Visualizaciones Sugeridas")
        
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        cat_cols = self.df.select_dtypes(include=['object']).columns.tolist()
        
        # Detectar columnas comunes
        possible_sales_cols = [col for col in numeric_cols if any(word in col.lower() for word in ['total', 'venta', 'precio', 'amount', 'value'])]
        possible_country_cols = [col for col in cat_cols if any(word in col.lower() for word in ['pais', 'country', 'region', 'ciudad', 'city'])]
        possible_date_cols = [col for col in self.df.columns if any(word in col.lower() for word in ['fecha', 'date', 'time', 'año', 'year'])]
        
        queries = []
        
        # Generar queries basadas en las columnas detectadas
        if possible_sales_cols and possible_country_cols:
            queries.append({
                'title': '🌍 Ventas Totales por País',
                'description': f'Mostrar {possible_sales_cols[0]} agrupado por {possible_country_cols[0]}',
                'chart_type': 'bar',
                'x_col': possible_country_cols[0],
                'y_col': possible_sales_cols[0],
                'agg_func': 'sum'
            })
        
        if len(numeric_cols) >= 2:
            queries.append({
                'title': '📈 Correlación entre Variables',
                'description': f'Relación entre {numeric_cols[0]} y {numeric_cols[1]}',
                'chart_type': 'scatter',
                'x_col': numeric_cols[0],
                'y_col': numeric_cols[1],
                'agg_func': None
            })
        
        if possible_date_cols and possible_sales_cols:
            queries.append({
                'title': '📅 Tendencia Temporal',
                'description': f'Evolución de {possible_sales_cols[0]} a lo largo del tiempo',
                'chart_type': 'line',
                'x_col': possible_date_cols[0],
                'y_col': possible_sales_cols[0],
                'agg_func': 'sum'
            })
        
        if len(cat_cols) > 0 and len(numeric_cols) > 0:
            queries.append({
                'title': '📊 Top 10 Categorías',
                'description': f'Las 10 principales categorías por {numeric_cols[0]}',
                'chart_type': 'bar',
                'x_col': cat_cols[0],
                'y_col': numeric_cols[0],
                'agg_func': 'sum',
                'limit': 10
            })
        
        # Mostrar botones para las queries
        if queries:
            cols = st.columns(min(len(queries), 3))
            for i, query in enumerate(queries):
                with cols[i % 3]:
                    if st.button(query['title'], key=f"query_{i}"):
                        self._execute_predefined_query(query)
        else:
            st.info("💡 Carga datos con columnas numéricas y categóricas para ver sugerencias de visualización")
    
    def _execute_predefined_query(self, query: Dict):
        """Ejecutar una query predefinida"""
        try:
            x_col = query['x_col']
            y_col = query['y_col']
            chart_type = query['chart_type']
            agg_func = query.get('agg_func')
            limit = query.get('limit')
            
            # Preparar datos
            if agg_func:
                if agg_func == 'sum':
                    plot_data = self.df.groupby(x_col)[y_col].sum().reset_index()
                elif agg_func == 'mean':
                    plot_data = self.df.groupby(x_col)[y_col].mean().reset_index()
                elif agg_func == 'count':
                    plot_data = self.df.groupby(x_col)[y_col].count().reset_index()
                else:
                    plot_data = self.df
            else:
                plot_data = self.df
            
            # Aplicar límite si se especifica
            if limit:
                plot_data = plot_data.nlargest(limit, y_col)
            
            # Crear visualización
            st.markdown(f"#### {query['title']}")
            
            if chart_type == 'bar':
                if self.plotly_available:
                    import plotly.express as px
                    fig = px.bar(plot_data, x=x_col, y=y_col, 
                               title=query['description'])
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    # Usar Streamlit nativo
                    plot_data_indexed = plot_data.set_index(x_col)
                    st.bar_chart(plot_data_indexed[y_col])
            
            elif chart_type == 'scatter':
                if self.plotly_available:
                    import plotly.express as px
                    fig = px.scatter(plot_data, x=x_col, y=y_col,
                                   title=query['description'])
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    # Usar Streamlit nativo
                    st.scatter_chart(plot_data[[x_col, y_col]].set_index(x_col))
            
            elif chart_type == 'line':
                if self.plotly_available:
                    import plotly.express as px
                    fig = px.line(plot_data, x=x_col, y=y_col,
                                title=query['description'])
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    # Usar Streamlit nativo
                    plot_data_indexed = plot_data.set_index(x_col)
                    st.line_chart(plot_data_indexed[y_col])
            
            # Mostrar código generado
            with st.expander("🐍 Ver código generado"):
                if agg_func:
                    st.code(f"""
# Agrupar datos
plot_data = df.groupby('{x_col}')['{y_col}'].{agg_func}().reset_index()

# Crear gráfico
import plotly.express as px
fig = px.{chart_type}(plot_data, x='{x_col}', y='{y_col}', 
                     title='{query["description"]}')
fig.show()
                    """, language='python')
                else:
                    st.code(f"""
# Crear gráfico directo
import plotly.express as px
fig = px.{chart_type}(df, x='{x_col}', y='{y_col}', 
                     title='{query["description"]}')
fig.show()
                    """, language='python')
            
        except Exception as e:
            st.error(f"❌ Error creando visualización: {e}")
            st.info("💡 Verifica que las columnas existan y tengan datos válidos")
    
    def render_custom_visualizer(self):
        """Renderizar visualizador personalizable"""
        st.markdown("### 🎨 Visualizador Personalizado")
        
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        cat_cols = self.df.select_dtypes(include=['object']).columns.tolist()
        all_cols = list(self.df.columns)
        
        if not all_cols:
            st.warning("No hay columnas disponibles")
            return
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            chart_type = st.selectbox(
                "📊 Tipo de Gráfico:",
                [
                    "bar", "line", "scatter", "area", "histogram",
                    "box", "violin", "pie", "sunburst", "treemap",
                    "heatmap", "density_heatmap", "bar_horizontal", 
                    "funnel", "waterfall", "polar"
                ],
                key="custom_chart_type"
            )
        
        with col2:
            x_col = st.selectbox(
                "📐 Eje X:",
                all_cols,
                key="custom_x_col"
            )
        
        with col3:
            # Definir columnas disponibles según el tipo de gráfico
            if chart_type in ["histogram"]:
                y_cols_available = all_cols
            elif chart_type in ["pie", "sunburst", "treemap", "funnel"]:
                y_cols_available = numeric_cols
            elif chart_type in ["heatmap", "density_heatmap"]:
                y_cols_available = numeric_cols
            else:
                y_cols_available = numeric_cols
            
            if y_cols_available:
                y_col = st.selectbox(
                    "📏 Eje Y:",
                    y_cols_available,
                    key="custom_y_col"
                )
            else:
                st.warning("No hay columnas numéricas disponibles para este tipo de gráfico")
                return
        
        # Opciones adicionales
        with st.expander("⚙️ Opciones Avanzadas"):
            col1, col2 = st.columns(2)
            
            with col1:
                if x_col in cat_cols and y_col in numeric_cols:
                    agg_func = st.selectbox(
                        "🔢 Función de Agregación:",
                        ["sum", "mean", "count", "max", "min"],
                        key="custom_agg"
                    )
                else:
                    agg_func = None
            
            with col2:
                limit_data = st.checkbox("📊 Limitar a Top N", key="custom_limit_check")
                if limit_data:
                    limit_n = st.number_input("N:", min_value=5, max_value=100, value=10, key="custom_limit_n")
                else:
                    limit_n = None
        
        # Generar visualización
        if st.button("🚀 Generar Visualización", key="generate_custom"):
            self._create_custom_visualization(chart_type, x_col, y_col, agg_func, limit_n)
    
    def _create_custom_visualization(self, chart_type: str, x_col: str, y_col: str, 
                                   agg_func: Optional[str], limit_n: Optional[int]):
        """Crear visualización personalizada"""
        try:
            # Preparar datos
            if agg_func and x_col != y_col:
                if agg_func == 'sum':
                    plot_data = self.df.groupby(x_col)[y_col].sum().reset_index()
                elif agg_func == 'mean':
                    plot_data = self.df.groupby(x_col)[y_col].mean().reset_index()
                elif agg_func == 'count':
                    plot_data = self.df.groupby(x_col)[y_col].count().reset_index()
                elif agg_func == 'max':
                    plot_data = self.df.groupby(x_col)[y_col].max().reset_index()
                elif agg_func == 'min':
                    plot_data = self.df.groupby(x_col)[y_col].min().reset_index()
                else:
                    plot_data = self.df
            else:
                plot_data = self.df
            
            # Aplicar límite
            if limit_n and agg_func:
                plot_data = plot_data.nlargest(limit_n, y_col)
            
            # Crear gráfico
            st.markdown(f"#### 📊 {chart_type.title()} de {y_col} por {x_col}")
            
            if self.plotly_available:
                import plotly.express as px
                import plotly.graph_objects as go
                
                if chart_type == 'bar':
                    fig = px.bar(plot_data, x=x_col, y=y_col)
                elif chart_type == 'line':
                    fig = px.line(plot_data, x=x_col, y=y_col)
                elif chart_type == 'scatter':
                    fig = px.scatter(plot_data, x=x_col, y=y_col)
                elif chart_type == 'area':
                    fig = px.area(plot_data, x=x_col, y=y_col)
                elif chart_type == 'histogram':
                    fig = px.histogram(plot_data, x=x_col)
                elif chart_type == 'box':
                    fig = px.box(plot_data, x=x_col, y=y_col)
                elif chart_type == 'violin':
                    fig = px.violin(plot_data, x=x_col, y=y_col)
                elif chart_type == 'pie':
                    fig = px.pie(plot_data, values=y_col, names=x_col)
                elif chart_type == 'sunburst':
                    if len(plot_data[x_col].unique()) <= 20:  # Limitar para evitar sobrecarga
                        fig = px.sunburst(plot_data, path=[x_col], values=y_col)
                    else:
                        st.warning("⚠️ Demasiadas categorías para sunburst. Limitando a top 20.")
                        plot_data_limited = plot_data.nlargest(20, y_col)
                        fig = px.sunburst(plot_data_limited, path=[x_col], values=y_col)
                elif chart_type == 'treemap':
                    fig = px.treemap(plot_data, path=[x_col], values=y_col)
                elif chart_type == 'heatmap':
                    if x_col != y_col:
                        pivot_data = plot_data.pivot_table(values=y_col, index=x_col, aggfunc='mean', fill_value=0)
                        fig = px.imshow(pivot_data, aspect="auto")
                    else:
                        st.warning("⚠️ Selecciona columnas diferentes para X e Y en heatmap")
                        return
                elif chart_type == 'density_heatmap':
                    fig = px.density_heatmap(plot_data, x=x_col, y=y_col)
                elif chart_type == 'bar_horizontal':
                    fig = px.bar(plot_data, x=y_col, y=x_col, orientation='h')
                elif chart_type == 'funnel':
                    fig = px.funnel(plot_data, x=y_col, y=x_col)
                elif chart_type == 'waterfall':
                    # Crear waterfall manualmente con plotly
                    fig = go.Figure(go.Waterfall(
                        name="Waterfall",
                        orientation="v",
                        measure=["relative"] * len(plot_data),
                        x=plot_data[x_col],
                        y=plot_data[y_col],
                        connector={"line": {"color": "rgb(63, 63, 63)"}},
                    ))
                elif chart_type == 'polar':
                    fig = px.line_polar(plot_data, r=y_col, theta=x_col, line_close=True)
                
                st.plotly_chart(fig, use_container_width=True)
            
            else:
                # Usar Streamlit nativo (solo tipos básicos disponibles)
                if chart_type in ['bar', 'line', 'area', 'bar_horizontal']:
                    plot_data_indexed = plot_data.set_index(x_col)
                    if chart_type == 'bar' or chart_type == 'bar_horizontal':
                        st.bar_chart(plot_data_indexed[y_col])
                    elif chart_type == 'line':
                        st.line_chart(plot_data_indexed[y_col])
                    elif chart_type == 'area':
                        st.area_chart(plot_data_indexed[y_col])
                
                elif chart_type == 'scatter':
                    st.scatter_chart(plot_data.set_index(x_col)[y_col])
                
                elif chart_type == 'histogram':
                    st.bar_chart(plot_data[x_col].value_counts())
                
                else:
                    # Para tipos avanzados sin Plotly
                    st.warning(f"⚠️ Gráfico '{chart_type}' requiere Plotly. Mostrando gráfico de barras como alternativa.")
                    plot_data_indexed = plot_data.set_index(x_col)
                    st.bar_chart(plot_data_indexed[y_col])
            
            # Mostrar estadísticas
            with st.expander("📈 Estadísticas de la visualización"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("📊 Puntos de datos", len(plot_data))
                with col2:
                    if y_col in plot_data.columns and plot_data[y_col].dtype in ['int64', 'float64']:
                        st.metric("📈 Valor máximo", f"{plot_data[y_col].max():.2f}")
                with col3:
                    if y_col in plot_data.columns and plot_data[y_col].dtype in ['int64', 'float64']:
                        st.metric("📉 Valor mínimo", f"{plot_data[y_col].min():.2f}")
        
        except Exception as e:
            st.error(f"❌ Error creando visualización: {e}")
            st.info("💡 Verifica que hayas seleccionado columnas compatibles")
    
    def render_data_table(self):
        """Renderizar tabla de datos interactiva"""
        if len(self.df) == 0:
            return
            
        with st.expander("📋 Ver Datos (Tabla Interactiva)"):
            # Opciones de visualización de tabla
            col1, col2, col3 = st.columns(3)
            
            with col1:
                show_rows = st.selectbox("📄 Filas a mostrar:", [10, 25, 50, 100], index=1)
            with col2:
                start_row = st.number_input("🔢 Desde fila:", min_value=0, max_value=len(self.df)-1, value=0)
            with col3:
                search_term = st.text_input("🔍 Buscar:", "")
            
            # Filtrar datos
            display_df = self.df.copy()
            
            if search_term:
                mask = display_df.astype(str).apply(lambda x: x.str.contains(search_term, case=False, na=False)).any(axis=1)
                display_df = display_df[mask]
            
            # Mostrar tabla
            end_row = min(start_row + show_rows, len(display_df))
            st.dataframe(
                display_df.iloc[start_row:end_row], 
                use_container_width=True,
                height=400
            )
            
            st.info(f"Mostrando filas {start_row+1} a {end_row} de {len(display_df)} total")
    
    def render(self):
        """Método principal para renderizar el visualizador inteligente"""
        st.header("🧠 Data Viewer Inteligente")
        
        st.markdown("""
        **Visualizador que se adapta automáticamente a los datos de PandasAI.**
        Convierte SmartDataFrames y maneja conflictos automáticamente.
        """)
        
        # Verificar que los datos sean válidos
        if len(self.df) == 0:
            st.warning("⚠️ No hay datos para visualizar")
            return
        
        if self.data_type == "Conversion Failed":
            st.error("❌ No se pudieron procesar los datos correctamente")
            return
        
        # Renderizar insights rápidos
        self.render_quick_insights()
        
        # Crear tabs para diferentes tipos de visualización
        tab1, tab2, tab3 = st.tabs(["🎯 Sugerencias", "🎨 Personalizado", "📋 Datos"])
        
        with tab1:
            self.render_predefined_queries()
        
        with tab2:
            self.render_custom_visualizer()
        
        with tab3:
            self.render_data_table()
        
        # Información técnica
        with st.expander("🔧 Información Técnica"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Tipo de datos detectado:** {self.data_type}")
                st.write(f"**Plotly disponible:** {'✅ Sí' if self.plotly_available else '❌ No'}")
            with col2:
                st.write(f"**Memoria usada:** {self.df.memory_usage(deep=True).sum() / 1024:.1f} KB")
                st.write(f"**Columnas procesadas:** {len(self.df.columns)}")


# Función principal para usar desde la aplicación principal
def render_drag_drop_visualizer_tab(df: pd.DataFrame):
    """Función principal para renderizar la pestaña Data Viewer Inteligente"""
    if df is None:
        st.error("❌ No hay datos cargados para el visualizador")
        return
    
    # Crear instancia del Data Viewer Inteligente
    viewer = SmartDataViewer(df)
    
    # Renderizar la pestaña
    viewer.render()