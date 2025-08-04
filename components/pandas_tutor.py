"""
👨‍🏫 Tutor de Pandas - Módulo para aprendizaje interactivo de Pandas
Funcionalidades:
- Enseñanza de múltiples métodos para operaciones comunes
- Ejemplos prácticos con datos reales del usuario
- Código ejecutable y explicaciones claras
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import Dict, List, Any

class PandasTutor:
    """Clase principal para el módulo Tutor de Pandas"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        self.categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
    
    def get_tutorial_response(self, query: str) -> Dict[str, Any]:
        """Generar respuesta tutorial basada en la consulta"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ["filtro", "filter", "filtrar"]):
            return self._get_filter_tutorial()
        elif any(word in query_lower for word in ["agrupo", "group", "agrupar"]):
            return self._get_group_tutorial()
        elif any(word in query_lower for word in ["ordenar", "sort", "orden"]):
            return self._get_sort_tutorial()
        elif any(word in query_lower for word in ["limpiar", "clean", "limpieza", "faltante"]):
            return self._get_clean_tutorial()
        elif any(word in query_lower for word in ["estadistica", "stats", "resumen", "describe"]):
            return self._get_stats_tutorial()
        elif any(word in query_lower for word in ["seleccionar", "select", "columna", "elegir"]):
            return self._get_select_tutorial()
        elif any(word in query_lower for word in ["crear", "nueva", "columna", "agregar"]):
            return self._get_create_tutorial()
        else:
            return self._get_default_response()
    
    def _get_filter_tutorial(self) -> Dict[str, Any]:
        """Tutorial para filtrar datos"""
        methods = []
        
        if self.numeric_cols:
            num_col = self.numeric_cols[0]
            sample_value = self.df[num_col].quantile(0.7)
            
            methods = [
                {
                    "title": "**🔧 Método 1: Boolean Indexing**",
                    "code": f"df[df['{num_col}'] > {sample_value:.0f}]",
                    "description": "✅ Más común y directo"
                },
                {
                    "title": "**🔧 Método 2: Query Method**",
                    "code": f"df.query('{num_col} > {sample_value:.0f}')",
                    "description": "✅ Más legible para condiciones complejas"
                },
                {
                    "title": "**🔧 Método 3: Loc with Condition**",
                    "code": f"df.loc[df['{num_col}'] > {sample_value:.0f}]",
                    "description": "✅ Más explícito y potente"
                }
            ]
        
        return {
            "title": "### 🎯 3 Mejores Formas de Filtrar Datos:",
            "methods": methods
        }
    
    def _get_group_tutorial(self) -> Dict[str, Any]:
        """Tutorial para agrupar datos"""
        methods = []
        
        if self.categorical_cols and self.numeric_cols:
            cat_col = self.categorical_cols[0]
            num_col = self.numeric_cols[0]
            
            methods = [
                {
                    "title": "**🔧 Método 1: GroupBy Simple**",
                    "code": f"df.groupby('{cat_col}')['{num_col}'].sum()",
                    "description": "✅ Para agregaciones simples"
                },
                {
                    "title": "**🔧 Método 2: GroupBy + Agg**",
                    "code": f"df.groupby('{cat_col}').agg({{'{num_col}': ['sum', 'mean']}})",
                    "description": "✅ Para múltiples agregaciones"
                },
                {
                    "title": "**🔧 Método 3: Pivot Table**",
                    "code": f"df.pivot_table(values='{num_col}', index='{cat_col}', aggfunc='sum')",
                    "description": "✅ Para tablas cruzadas"
                }
            ]
        
        return {
            "title": "### 🎯 3 Mejores Formas de Agrupar Datos:",
            "methods": methods
        }
    
    def _get_sort_tutorial(self) -> Dict[str, Any]:
        """Tutorial para ordenar datos"""
        methods = []
        
        if self.numeric_cols:
            num_col = self.numeric_cols[0]
            
            methods = [
                {
                    "title": "**🔧 Método 1: Sort Values**",
                    "code": f"df.sort_values('{num_col}', ascending=False)",
                    "description": "✅ Más común y versátil"
                },
                {
                    "title": "**🔧 Método 2: Nlargest/Nsmallest**",
                    "code": f"df.nlargest(10, '{num_col}')",
                    "description": "✅ Para top N valores"
                },
                {
                    "title": "**🔧 Método 3: Sort Index**",
                    "code": "df.sort_index(ascending=True)",
                    "description": "✅ Para ordenar por índice"
                }
            ]
        
        return {
            "title": "### 🎯 3 Mejores Formas de Ordenar Datos:",
            "methods": methods
        }
    
    def _get_clean_tutorial(self) -> Dict[str, Any]:
        """Tutorial para limpiar datos"""
        methods = [
            {
                "title": "**🔧 Método 1: Drop NA**",
                "code": "df.dropna()  # Eliminar filas con valores faltantes",
                "description": "✅ Elimina completamente los NaN"
            },
            {
                "title": "**🔧 Método 2: Fill NA**",
                "code": f"df['{self.numeric_cols[0]}'].fillna(df['{self.numeric_cols[0]}'].mean())" if self.numeric_cols else "df.fillna('valor')",
                "description": "✅ Rellena con promedio/valor"
            },
            {
                "title": "**🔧 Método 3: Replace**",
                "code": f"df['{self.categorical_cols[0]}'].replace('valor_viejo', 'valor_nuevo')" if self.categorical_cols else "df.replace('viejo', 'nuevo')",
                "description": "✅ Reemplaza valores específicos"
            }
        ]
        
        return {
            "title": "### 🎯 3 Mejores Formas de Limpiar Datos:",
            "methods": methods
        }
    
    def _get_stats_tutorial(self) -> Dict[str, Any]:
        """Tutorial para estadísticas"""
        methods = [
            {
                "title": "**🔧 Método 1: Describe**",
                "code": "df.describe()  # Estadísticas básicas",
                "description": "✅ Resumen estadístico completo"
            },
            {
                "title": "**🔧 Método 2: Value Counts**",
                "code": f"df['{self.categorical_cols[0]}'].value_counts()" if self.categorical_cols else "df['columna'].value_counts()",
                "description": "✅ Frecuencia de valores únicos"
            },
            {
                "title": "**🔧 Método 3: Info**",
                "code": "df.info()  # Información general",
                "description": "✅ Tipos de datos y memoria"
            }
        ]
        
        return {
            "title": "### 🎯 3 Mejores Formas de Obtener Estadísticas:",
            "methods": methods
        }
    
    def _get_select_tutorial(self) -> Dict[str, Any]:
        """Tutorial para seleccionar columnas"""
        methods = []
        
        if len(self.df.columns) >= 2:
            cols = self.df.columns[:2].tolist()
            col1_name = self.df.columns[0]
            col2_name = self.df.columns[1]
            
            methods = [
                {
                    "title": "**🔧 Método 1: Brackets**",
                    "code": f"df[{cols}]",
                    "description": "✅ Más simple y directo"
                },
                {
                    "title": "**🔧 Método 2: Loc**",
                    "code": f"df.loc[:, '{col1_name}':'{col2_name}']",
                    "description": "✅ Para rangos de columnas"
                },
                {
                    "title": "**🔧 Método 3: Filter**",
                    "code": "df.filter(regex='^[A-C]')  # Columnas que empiecen con A, B o C",
                    "description": "✅ Para patrones complejos"
                }
            ]
        
        return {
            "title": "### 🎯 3 Mejores Formas de Seleccionar Columnas:",
            "methods": methods
        }
    
    def _get_create_tutorial(self) -> Dict[str, Any]:
        """Tutorial para crear columnas"""
        methods = []
        
        if self.numeric_cols:
            num_col = self.numeric_cols[0]
            
            methods = [
                {
                    "title": "**🔧 Método 1: Asignación Directa**",
                    "code": f"df['nueva_col'] = df['{num_col}'] * 2",
                    "description": "✅ Más simple y común"
                },
                {
                    "title": "**🔧 Método 2: Assign**",
                    "code": f"df.assign(nueva_col=df['{num_col}'] * 2)",
                    "description": "✅ Para múltiples columnas"
                },
                {
                    "title": "**🔧 Método 3: Apply**",
                    "code": f"df['{num_col}'].apply(lambda x: x * 2)",
                    "description": "✅ Para funciones complejas"
                }
            ]
        
        return {
            "title": "### 🎯 3 Mejores Formas de Crear Nuevas Columnas:",
            "methods": methods
        }
    
    def _get_default_response(self) -> Dict[str, Any]:
        """Respuesta por defecto"""
        return {
            "title": "🤖 Sugerencias:",
            "message": "Intenta preguntas como: 'filtrar datos', 'agrupar datos', 'ordenar datos', 'limpiar datos', 'estadísticas', 'seleccionar columnas', 'crear columnas', etc."
        }
    
    def render_tutorial_response(self, tutorial_data: Dict[str, Any]):
        """Renderizar respuesta del tutorial"""
        st.markdown(tutorial_data["title"])
        
        if "methods" in tutorial_data:
            col1, col2, col3 = st.columns(3)
            
            for i, method in enumerate(tutorial_data["methods"]):
                with [col1, col2, col3][i % 3]:
                    st.markdown(method["title"])
                    st.code(method["code"], language='python')
                    st.caption(method["description"])
        
        elif "message" in tutorial_data:
            st.info(tutorial_data["message"])
    
    def render(self):
        """Método principal para renderizar la pestaña Tutor de Pandas"""
        st.header("👨‍🏫 Tutor de Pandas Interactivo")
        
        st.markdown("""
        **¿Qué quieres aprender?** Pregunta sobre cualquier operación de pandas y te mostraré 
        las 3 mejores formas de hacerlo usando TUS datos reales.
        """)
        
        # Input para preguntas del tutor
        tutor_query = st.text_input("🤔 Pregunta algo como: '¿Cómo filtro datos?' o '¿Cómo agrupo por columna?'")
        
        if tutor_query:
            st.markdown("---")
            st.subheader(f"📚 Respuesta para: '{tutor_query}'")
            
            # Generar y mostrar respuesta tutorial
            tutorial_data = self.get_tutorial_response(tutor_query)
            self.render_tutorial_response(tutorial_data)

# Función principal para usar desde la aplicación principal
def render_pandas_tutor_tab(df: pd.DataFrame):
    """Función principal para renderizar la pestaña Tutor de Pandas"""
    if df is None or df.empty:
        st.error("❌ No hay datos cargados para el Tutor de Pandas")
        return
    
    # Crear instancia del Tutor de Pandas
    tutor = PandasTutor(df)
    
    # Renderizar la pestaña
    tutor.render()