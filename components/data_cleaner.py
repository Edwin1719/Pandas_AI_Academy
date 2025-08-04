"""
🧹 Data Cleaner & Transformer - Módulo para limpieza y transformación de datos
Funcionalidades:
- Manejo avanzado de valores faltantes (5+ métodos)
- Detección y tratamiento de outliers
- Transformaciones básicas (scaling, encoding)
- Feature Engineering automático
- Data Validation rules engine
- Export/Import de pipelines de limpieza
- Generación de código Python educativo
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import Dict, List, Any, Tuple, Optional
from scipy import stats as scipy_stats
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler, LabelEncoder, OneHotEncoder
from sklearn.impute import SimpleImputer, KNNImputer
from sklearn.ensemble import IsolationForest
import json
import base64
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class DataCleaner:
    """Clase principal para el módulo Data Cleaner & Transformer"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.original_df = df.copy()
        self.numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        self.categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        self.datetime_cols = df.select_dtypes(include=['datetime']).columns.tolist()
        self.cleaning_steps = []
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Inicializar variables de session state"""
        if 'cleaned_df' not in st.session_state:
            st.session_state.cleaned_df = self.df.copy()
        if 'cleaning_pipeline' not in st.session_state:
            st.session_state.cleaning_pipeline = []
        if 'current_step' not in st.session_state:
            st.session_state.current_step = 1
    
    def render(self):
        """Método principal para renderizar el módulo"""
        st.header("🧹 Data Cleaner & Transformer")
        st.markdown("### Limpieza y transformación de datos paso a paso")
        
        # MODO DUAL - Selector principal
        st.markdown("---")
        col1, col2 = st.columns([3, 1])
        
        with col1:
            mode = st.radio(
                "🎯 **Modo de Operación:**",
                ["📚 Educativo (Solo mostrar código y ejemplos)", "⚡ Aplicado (Transformar datos realmente)"],
                help="📚 Educativo: Solo genera código Python sin modificar datos.\n⚡ Aplicado: Aplica transformaciones al DataFrame para usar en ML."
            )
            
        with col2:
            if mode == "📚 Educativo (Solo mostrar código y ejemplos)":
                st.success("📚 **MODO EDUCATIVO**")
                st.info("🛡️ Tus datos están seguros")
            else:
                st.warning("⚡ **MODO APLICADO**")
                st.info("🔄 Se modificarán los datos")
        
        # Guardar modo en session state
        st.session_state.cleaner_mode = "educational" if "Educativo" in mode else "applied"
        
        st.markdown("---")
        
        # Navegación de pasos
        steps = [
            "📊 Progreso",
            "1️⃣ Missing Values",
            "2️⃣ Outliers", 
            "3️⃣ Transformations",
            "4️⃣ Feature Engineering",
            "5️⃣ Data Validation",
            "6️⃣ Pipeline Export"
        ]
        
        # Crear tabs para cada paso
        tabs = st.tabs(steps)
        
        with tabs[0]:
            self.render_progress_tab()
            
        with tabs[1]:
            self.render_step1_missing_values()
            
        with tabs[2]:
            self.render_step2_outliers()
            
        with tabs[3]:
            self.render_step3_transformations()
            
        with tabs[4]:
            self.render_step4_feature_engineering()
            
        with tabs[5]:
            self.render_step5_data_validation()
            
        with tabs[6]:
            self.render_step6_pipeline_export()
    
    def render_step1_missing_values(self):
        """Paso 1: Manejo de Valores Faltantes"""
        st.subheader("🔍 Paso 1: Análisis y Tratamiento de Valores Faltantes")
        
        # Análisis inicial
        missing_data = st.session_state.cleaned_df.isnull().sum()
        missing_percent = (missing_data / len(st.session_state.cleaned_df) * 100).round(2)
        
        if missing_data.sum() == 0:
            st.success("✅ No se encontraron valores faltantes en el dataset")
            return
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown("**📊 Resumen de Valores Faltantes:**")
            
            missing_df = pd.DataFrame({
                'Columna': missing_data.index,
                'Valores Faltantes': missing_data.values,
                '% Faltantes': missing_percent.values
            })
            missing_df = missing_df[missing_df['Valores Faltantes'] > 0].sort_values('% Faltantes', ascending=False)
            
            if not missing_df.empty:
                st.dataframe(missing_df, use_container_width=True)
                
                # Visualización de valores faltantes
                fig = px.bar(missing_df, x='Columna', y='% Faltantes', 
                           title='Porcentaje de Valores Faltantes por Columna')
                fig.update_layout(xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("**🛠️ Métodos de Imputación Disponibles:**")
            
            # Seleccionar columna a tratar
            cols_with_missing = missing_df['Columna'].tolist()
            if cols_with_missing:
                selected_col = st.selectbox("Selecciona columna a tratar:", cols_with_missing)
                
                # Determinar tipo de columna
                is_numeric = selected_col in self.numeric_cols
                
                if is_numeric:
                    methods = {
                        "Media": "mean",
                        "Mediana": "median", 
                        "Moda": "mode",
                        "Valor Constante": "constant",
                        "KNN Imputer": "knn",
                        "Forward Fill": "ffill",
                        "Backward Fill": "bfill"
                    }
                else:
                    methods = {
                        "Moda": "mode",
                        "Valor Constante": "constant",
                        "Forward Fill": "ffill",
                        "Backward Fill": "bfill"
                    }
                
                method = st.selectbox("Método de imputación:", list(methods.keys()))
                
                # Parámetros adicionales
                if method == "Valor Constante":
                    if is_numeric:
                        fill_value = st.number_input("Valor para imputar:", value=0.0)
                    else:
                        fill_value = st.text_input("Valor para imputar:", value="Unknown")
                elif method == "KNN Imputer":
                    n_neighbors = st.slider("Número de vecinos:", 1, 10, 5)
                
                # Botón para aplicar/mostrar
                button_text = "📚 Mostrar Código" if st.session_state.cleaner_mode == "educational" else "⚡ Aplicar Imputación"
                if st.button(button_text, key="apply_imputation"):
                    code_lines = []
                    original_data = st.session_state.cleaned_df[selected_col].copy()
                    
                    try:
                        if method == "Media":
                            fill_val = st.session_state.cleaned_df[selected_col].mean()
                            code_lines.append(f"# Imputación por media")
                            code_lines.append(f"df['{selected_col}'].fillna(df['{selected_col}'].mean(), inplace=True)")
                            
                            # Solo aplicar si está en modo aplicado
                            if st.session_state.cleaner_mode == "applied":
                                st.session_state.cleaned_df[selected_col].fillna(fill_val, inplace=True)
                            
                        elif method == "Mediana":
                            fill_val = st.session_state.cleaned_df[selected_col].median()
                            code_lines.append(f"# Imputación por mediana")
                            code_lines.append(f"df['{selected_col}'].fillna(df['{selected_col}'].median(), inplace=True)")
                            
                            # Solo aplicar si está en modo aplicado
                            if st.session_state.cleaner_mode == "applied":
                                st.session_state.cleaned_df[selected_col].fillna(fill_val, inplace=True)
                            
                        elif method == "Moda":
                            fill_val = st.session_state.cleaned_df[selected_col].mode().iloc[0]
                            code_lines.append(f"# Imputación por moda")
                            code_lines.append(f"df['{selected_col}'].fillna(df['{selected_col}'].mode().iloc[0], inplace=True)")
                            
                            # Solo aplicar si está en modo aplicado
                            if st.session_state.cleaner_mode == "applied":
                                st.session_state.cleaned_df[selected_col].fillna(fill_val, inplace=True)
                            
                        elif method == "Valor Constante":
                            code_lines.append(f"# Imputación por valor constante")
                            code_lines.append(f"df['{selected_col}'].fillna({repr(fill_value)}, inplace=True)")
                            
                            # Solo aplicar si está en modo aplicado
                            if st.session_state.cleaner_mode == "applied":
                                st.session_state.cleaned_df[selected_col].fillna(fill_value, inplace=True)
                            
                        elif method == "KNN Imputer":
                            code_lines.append(f"# Imputación KNN")
                            code_lines.append(f"from sklearn.impute import KNNImputer")
                            code_lines.append(f"imputer = KNNImputer(n_neighbors={n_neighbors})")
                            code_lines.append(f"df_numeric = df.select_dtypes(include=[np.number])")
                            code_lines.append(f"imputed_values = imputer.fit_transform(df_numeric)")
                            code_lines.append(f"df['{selected_col}'] = imputed_values[:, df_numeric.columns.get_loc('{selected_col}')]")
                            
                            # Solo aplicar si está en modo aplicado
                            if st.session_state.cleaner_mode == "applied":
                                from sklearn.impute import KNNImputer
                                imputer = KNNImputer(n_neighbors=n_neighbors)
                                col_idx = st.session_state.cleaned_df.columns.get_loc(selected_col)
                                imputed_values = imputer.fit_transform(st.session_state.cleaned_df.select_dtypes(include=[np.number]))
                                st.session_state.cleaned_df[selected_col] = imputed_values[:, col_idx]
                            
                        elif method == "Forward Fill":
                            code_lines.append(f"# Forward fill")
                            code_lines.append(f"df['{selected_col}'].fillna(method='ffill', inplace=True)")
                            
                            # Solo aplicar si está en modo aplicado
                            if st.session_state.cleaner_mode == "applied":
                                st.session_state.cleaned_df[selected_col].fillna(method='ffill', inplace=True)
                            
                        elif method == "Backward Fill":
                            code_lines.append(f"# Backward fill")
                            code_lines.append(f"df['{selected_col}'].fillna(method='bfill', inplace=True)")
                            
                            # Solo aplicar si está en modo aplicado
                            if st.session_state.cleaner_mode == "applied":
                                st.session_state.cleaned_df[selected_col].fillna(method='bfill', inplace=True)
                        
                        # Mostrar mensaje según el modo
                        if st.session_state.cleaner_mode == "educational":
                            st.info(f"📚 **Modo Educativo:** Código generado para imputar '{selected_col}' con {method}")
                            st.markdown("**💡 Explicación:**")
                            if method == "Media":
                                st.write("• **Media:** Reemplaza valores faltantes con el promedio. Ideal para distribuciones normales.")
                            elif method == "Mediana":
                                st.write("• **Mediana:** Más robusta ante outliers que la media. Buena para distribuciones asimétricas.")
                            # Mostrar preview del resultado
                            st.markdown("**👀 Preview del resultado (sin aplicar):**")
                            preview_df = original_data.copy()
                            if method == "Media" and selected_col in self.numeric_cols:
                                preview_df.fillna(preview_df.mean(), inplace=True)
                            elif method == "Mediana" and selected_col in self.numeric_cols:
                                preview_df.fillna(preview_df.median(), inplace=True)
                            elif method == "Moda":
                                preview_df.fillna(preview_df.mode().iloc[0], inplace=True)
                            st.write(f"Valores faltantes antes: {original_data.isnull().sum()}")
                            st.write(f"Valores faltantes después: {preview_df.isnull().sum()}")
                        else:
                            st.success(f"✅ Imputación aplicada a la columna '{selected_col}'")
                            # Guardar en pipeline solo si se aplicó
                            step_info = {
                                'step': 'missing_values',
                                'column': selected_col,
                                'method': method,
                                'code': '\n'.join(code_lines),
                                'timestamp': datetime.now().isoformat()
                            }
                            st.session_state.cleaning_pipeline.append(step_info)
                        
                        # Mostrar código generado
                        st.markdown("**📝 Código Python generado:**")
                        st.code('\n'.join(code_lines), language='python')
                        
                        # Rerun para actualizar visualización
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"❌ Error aplicando imputación: {str(e)}")
    
    def render_step2_outliers(self):
        """Paso 2: Detección y Tratamiento de Outliers"""
        st.subheader("🎯 Paso 2: Detección y Tratamiento de Outliers")
        
        if not self.numeric_cols:
            st.warning("⚠️ No hay columnas numéricas para análisis de outliers")
            return
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown("**📊 Selección de Columna y Método:**")
            selected_col = st.selectbox("Columna numérica:", self.numeric_cols, key="outlier_col")
            
            detection_methods = {
                "IQR (Rango Intercuartílico)": "iqr",
                "Z-Score": "zscore", 
                "Isolation Forest": "isolation_forest"
            }
            method = st.selectbox("Método de detección:", list(detection_methods.keys()))
            
            # Parámetros específicos
            if method == "Z-Score":
                threshold = st.slider("Umbral Z-Score:", 1.0, 4.0, 3.0, 0.1)
            elif method == "Isolation Forest":
                contamination = st.slider("Contaminación esperada:", 0.01, 0.3, 0.1, 0.01)
            
            # Detectar outliers
            if st.button("Detectar Outliers", key="detect_outliers"):
                outliers_mask = self.detect_outliers(selected_col, detection_methods[method], 
                                                   threshold if method == "Z-Score" else contamination if method == "Isolation Forest" else None)
                st.session_state.outliers_mask = outliers_mask
                st.session_state.outliers_col = selected_col
                st.session_state.outliers_method = method
        
        with col2:
            # Mostrar resultados de detección
            if 'outliers_mask' in st.session_state:
                outliers_count = st.session_state.outliers_mask.sum()
                total_count = len(st.session_state.cleaned_df)
                outliers_percent = (outliers_count / total_count * 100)
                
                st.metric("🎯 Outliers Detectados", f"{outliers_count} ({outliers_percent:.1f}%)")
                
                # Visualización
                fig = self.plot_outliers(st.session_state.outliers_col, st.session_state.outliers_mask)
                st.plotly_chart(fig, use_container_width=True)
                
                # Opciones de tratamiento
                st.markdown("**🛠️ Opciones de Tratamiento:**")
                treatment_options = {
                    "Eliminar outliers": "remove",
                    "Capping (winsorizing)": "cap",
                    "Transformación log": "log_transform",
                    "No hacer nada": "none"
                }
                treatment = st.selectbox("Tratamiento:", list(treatment_options.keys()))
                
                button_text = "📚 Mostrar Código" if st.session_state.cleaner_mode == "educational" else "⚡ Aplicar Tratamiento"
                if st.button(button_text, key="apply_outlier_treatment"):
                    code_lines = self.apply_outlier_treatment(st.session_state.outliers_col, 
                                                            st.session_state.outliers_mask, 
                                                            treatment_options[treatment],
                                                            st.session_state.cleaner_mode)
                    if code_lines:
                        if st.session_state.cleaner_mode == "educational":
                            st.info(f"📚 **Modo Educativo:** Código generado para tratar outliers con '{treatment}'")
                            st.markdown("**💡 Explicación:**")
                            if treatment == "Eliminar outliers":
                                st.write("• **Eliminar:** Remueve filas con outliers. Reduce el tamaño del dataset.")
                            elif treatment == "Capping (winsorizing)":
                                st.write("• **Capping:** Limita valores extremos a percentiles. Preserva todas las filas.")
                            elif treatment == "Transformación log":
                                st.write("• **Log:** Reduce la varianza y normaliza distribuciones asimétricas.")
                        else:
                            st.success(f"✅ Tratamiento '{treatment}' aplicado")
                            # Guardar en pipeline solo si se aplicó
                            step_info = {
                                'step': 'outliers',
                                'column': st.session_state.outliers_col,
                                'method': st.session_state.outliers_method,
                                'treatment': treatment,
                                'code': '\n'.join(code_lines),
                                'timestamp': datetime.now().isoformat()
                            }
                            st.session_state.cleaning_pipeline.append(step_info)
                        
                        st.markdown("**📝 Código Python generado:**")
                        st.code('\n'.join(code_lines), language='python')
    
    def render_step3_transformations(self):
        """Paso 3: Transformaciones Básicas"""
        st.subheader("⚡ Paso 3: Transformaciones y Encoding")
        
        tab1, tab2 = st.tabs(["🔢 Scaling Numérico", "🏷️ Encoding Categórico"])
        
        with tab1:
            if not self.numeric_cols:
                st.warning("⚠️ No hay columnas numéricas para scaling")
            else:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**📊 Scaling de Variables Numéricas:**")
                    selected_cols = st.multiselect("Columnas a escalar:", self.numeric_cols)
                    
                    scaling_methods = {
                        "StandardScaler (Z-score)": "standard",
                        "MinMaxScaler (0-1)": "minmax",
                        "RobustScaler (mediana y MAD)": "robust"
                    }
                    scaling_method = st.selectbox("Método de scaling:", list(scaling_methods.keys()))
                    
                    button_text = "📚 Mostrar Código" if st.session_state.cleaner_mode == "educational" else "⚡ Aplicar Scaling"
                if st.button(button_text, key="apply_scaling") and selected_cols:
                        code_lines = self.apply_scaling(selected_cols, scaling_methods[scaling_method], st.session_state.cleaner_mode)
                        
                        if st.session_state.cleaner_mode == "educational":
                            st.info(f"📚 **Modo Educativo:** Código generado para scaling de {len(selected_cols)} columnas")
                            st.markdown("**💡 Explicación:**")
                            if "Standard" in scaling_method:
                                st.write("• **StandardScaler:** Media=0, Desviación=1. Ideal para algoritmos que asumen normalidad.")
                            elif "MinMax" in scaling_method:
                                st.write("• **MinMaxScaler:** Escala a rango [0,1]. Preserva relaciones originales.")
                            elif "Robust" in scaling_method:
                                st.write("• **RobustScaler:** Usa mediana y MAD. Robusto ante outliers.")
                        else:
                            st.success(f"✅ Scaling aplicado a {len(selected_cols)} columnas")
                            # Guardar en pipeline solo si se aplicó
                            step_info = {
                                'step': 'scaling',
                                'columns': selected_cols,
                                'method': scaling_method,
                                'code': '\n'.join(code_lines),
                                'timestamp': datetime.now().isoformat()
                            }
                            st.session_state.cleaning_pipeline.append(step_info)
                        
                        # Mostrar código generado
                        st.markdown("**📝 Código Python generado:**")
                        st.code('\n'.join(code_lines), language='python')
                
                with col2:
                    # Comparación antes/después
                    if selected_cols and len(selected_cols) > 0:
                        sample_col = selected_cols[0]
                        if sample_col in st.session_state.cleaned_df.columns:
                            fig = self.plot_scaling_comparison(sample_col)
                            st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            if not self.categorical_cols:
                st.warning("⚠️ No hay columnas categóricas para encoding")
            else:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**🏷️ Encoding de Variables Categóricas:**")
                    selected_col = st.selectbox("Columna categórica:", self.categorical_cols, key="encoding_col")
                    
                    encoding_methods = {
                        "Label Encoding": "label",
                        "One-Hot Encoding": "onehot",
                        "Frequency Encoding": "frequency"
                    }
                    encoding_method = st.selectbox("Método de encoding:", list(encoding_methods.keys()))
                    
                    button_text = "📚 Mostrar Código" if st.session_state.cleaner_mode == "educational" else "⚡ Aplicar Encoding"
                    if st.button(button_text, key="apply_encoding"):
                        code_lines = self.apply_encoding(selected_col, encoding_methods[encoding_method], st.session_state.cleaner_mode)
                        
                        if st.session_state.cleaner_mode == "educational":
                            st.info(f"📚 **Modo Educativo:** Código generado para encoding de '{selected_col}'")
                            st.markdown("**💡 Explicación:**")
                            if "Label" in encoding_method:
                                st.write("• **Label Encoding:** Asigna números únicos. Cuidado con orden implícito.")
                            elif "One-Hot" in encoding_method:
                                st.write("• **One-Hot Encoding:** Crea columnas binarias. Aumenta dimensionalidad.")
                            elif "Frequency" in encoding_method:
                                st.write("• **Frequency Encoding:** Reemplaza por frecuencia de aparición.")
                        else:
                            st.success(f"✅ Encoding aplicado a '{selected_col}'")
                            # Guardar en pipeline solo si se aplicó
                            step_info = {
                                'step': 'encoding',
                                'column': selected_col,
                                'method': encoding_method,
                                'code': '\n'.join(code_lines),
                                'timestamp': datetime.now().isoformat()
                            }
                            st.session_state.cleaning_pipeline.append(step_info)
                        
                        # Mostrar código generado
                        st.markdown("**📝 Código Python generado:**")
                        st.code('\n'.join(code_lines), language='python')
                
                with col2:
                    # Vista previa del encoding
                    if selected_col:
                        st.markdown(f"**👀 Vista previa - {selected_col}:**")
                        unique_vals = st.session_state.cleaned_df[selected_col].value_counts().head(10)
                        st.bar_chart(unique_vals)
    
    def render_step4_feature_engineering(self):
        """Paso 4: Feature Engineering Automático"""
        st.subheader("🤖 Paso 4: Feature Engineering Automático")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**🛠️ Creación Automática de Features:**")
            
            feature_options = st.multiselect(
                "Selecciona tipos de features a crear:",
                [
                    "Interacciones numéricas (multiplicación)",
                    "Ratios entre variables",
                    "Binning de variables continuas", 
                    "Features temporales (si hay fechas)",
                    "Agregaciones por grupos"
                ]
            )
            
            if "Interacciones numéricas (multiplicación)" in feature_options:
                st.markdown("**🔢 Interacciones Numéricas:**")
                if len(self.numeric_cols) >= 2:
                    interaction_cols = st.multiselect("Columnas para interacciones:", self.numeric_cols[:5])
            
            if "Binning de variables continuas" in feature_options:
                st.markdown("**📊 Binning:**")
                binning_col = st.selectbox("Columna para binning:", self.numeric_cols, key="binning_col")
                n_bins = st.slider("Número de bins:", 3, 10, 5)
            
            button_text = "📚 Mostrar Código" if st.session_state.cleaner_mode == "educational" else "⚡ Crear Features"
            if st.button(button_text, key="create_features"):
                code_lines = self.create_automatic_features(feature_options, locals(), st.session_state.cleaner_mode)
                if code_lines:
                    if st.session_state.cleaner_mode == "educational":
                        st.info("📚 **Modo Educativo:** Código generado para feature engineering automático")
                        st.markdown("**💡 Explicación:**")
                        st.write("• **Interacciones:** Multiplica variables para capturar relaciones no lineales")
                        st.write("• **Ratios:** División entre variables puede revelar patrones ocultos")
                        st.write("• **Binning:** Convierte variables continuas en categóricas")
                    else:
                        st.success("✅ Features automáticos creados")
                        # Guardar en pipeline solo si se aplicó
                        step_info = {
                            'step': 'feature_engineering',
                            'features': feature_options,
                            'code': '\n'.join(code_lines),
                            'timestamp': datetime.now().isoformat()
                        }
                        st.session_state.cleaning_pipeline.append(step_info)
                    
                    # Mostrar código generado
                    st.markdown("**📝 Código Python generado:**")
                    st.code('\n'.join(code_lines), language='python')
        
        with col2:
            # Resumen de nuevas features
            st.markdown("**📈 Resumen de Features:**")
            original_cols = len(self.original_df.columns)
            current_cols = len(st.session_state.cleaned_df.columns)
            new_features = current_cols - original_cols
            
            if new_features > 0:
                st.metric("Nuevas Features Creadas", new_features)
                
                # Mostrar las nuevas columnas
                new_cols = [col for col in st.session_state.cleaned_df.columns if col not in self.original_df.columns]
                if new_cols:
                    st.markdown("**🆕 Columnas añadidas:**")
                    for col in new_cols[:10]:
                        st.write(f"• {col}")
                    if len(new_cols) > 10:
                        st.write(f"... y {len(new_cols) - 10} más")
    
    def render_step5_data_validation(self):
        """Paso 5: Validación de Datos"""
        st.subheader("✅ Paso 5: Validación de Calidad de Datos")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**🔍 Reglas de Validación:**")
            
            validation_rules = []
            
            # Regla: Valores no negativos
            non_negative_cols = st.multiselect(
                "Columnas que no deben ser negativas:",
                self.numeric_cols
            )
            if non_negative_cols:
                validation_rules.append(("non_negative", non_negative_cols))
            
            # Regla: Rango de valores
            if st.checkbox("Validar rangos específicos"):
                range_col = st.selectbox("Columna:", self.numeric_cols, key="range_col")
                min_val = st.number_input("Valor mínimo:", value=0.0, key="min_val")
                max_val = st.number_input("Valor máximo:", value=100.0, key="max_val")
                validation_rules.append(("range", range_col, min_val, max_val))
            
            # Regla: Valores únicos
            unique_cols = st.multiselect(
                "Columnas que deben tener valores únicos:",
                st.session_state.cleaned_df.columns.tolist()
            )
            if unique_cols:
                validation_rules.append(("unique", unique_cols))
            
            if st.button("Ejecutar Validación", key="run_validation"):
                validation_results, code_lines = self.run_data_validation(validation_rules)
                st.session_state.validation_results = validation_results
                
                # Mostrar código generado
                if code_lines:
                    st.markdown("**📝 Código Python generado:**")
                    st.code('\n'.join(code_lines), language='python')
                    
                    # Guardar en pipeline
                    step_info = {
                        'step': 'data_validation',
                        'rules': validation_rules,
                        'code': '\n'.join(code_lines),
                        'timestamp': datetime.now().isoformat()
                    }
                    st.session_state.cleaning_pipeline.append(step_info)
        
        with col2:
            # Mostrar resultados de validación
            if 'validation_results' in st.session_state:
                st.markdown("**📋 Resultados de Validación:**")
                
                results = st.session_state.validation_results
                total_errors = sum(len(errors) for errors in results.values())
                
                if total_errors == 0:
                    st.success("✅ Todos los tests de validación pasaron")
                else:
                    st.error(f"❌ Se encontraron {total_errors} errores de validación")
                    
                    for rule_type, errors in results.items():
                        if errors:
                            st.markdown(f"**{rule_type}:**")
                            for error in errors:
                                st.write(f"• {error}")
    
    def render_step6_pipeline_export(self):
        """Paso 6: Export/Import de Pipeline"""
        st.subheader("💾 Paso 6: Gestión de Pipeline de Limpieza")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**📤 Exportar Pipeline:**")
            
            if st.session_state.cleaning_pipeline:
                pipeline_summary = f"Pipeline con {len(st.session_state.cleaning_pipeline)} pasos:"
                st.write(pipeline_summary)
                
                for i, step in enumerate(st.session_state.cleaning_pipeline, 1):
                    st.write(f"{i}. {step['step'].title()}: {step.get('column', 'N/A')}")
                
                # Generar código completo
                if st.button("Generar Código Completo", key="generate_full_code"):
                    full_code = self.generate_full_pipeline_code()
                    st.markdown("**📝 Código Python del Pipeline Completo:**")
                    st.code(full_code, language='python')
                    
                    # Botón de descarga
                    st.download_button(
                        label="📥 Descargar Código Python",
                        data=full_code,
                        file_name=f"data_cleaning_pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.py",
                        mime="text/plain"
                    )
                
                # Exportar pipeline como JSON
                pipeline_json = json.dumps(st.session_state.cleaning_pipeline, indent=2)
                st.download_button(
                    label="📥 Descargar Pipeline (JSON)",
                    data=pipeline_json,
                    file_name=f"cleaning_pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
            else:
                st.info("ℹ️ No hay pasos en el pipeline para exportar")
        
        with col2:
            st.markdown("**📥 Importar Pipeline:**")
            
            uploaded_file = st.file_uploader(
                "Cargar pipeline JSON:",
                type=['json'],
                key="import_pipeline"
            )
            
            if uploaded_file:
                try:
                    pipeline_data = json.load(uploaded_file)
                    if st.button("Aplicar Pipeline Importado", key="apply_imported"):
                        st.session_state.cleaning_pipeline = pipeline_data
                        st.success("✅ Pipeline importado exitosamente")
                        
                        # Mostrar resumen
                        st.write(f"Pipeline con {len(pipeline_data)} pasos importado")
                        
                except Exception as e:
                    st.error(f"❌ Error importando pipeline: {str(e)}")
            
            # Reset pipeline
            if st.button("🔄 Reset Pipeline", key="reset_pipeline"):
                st.session_state.cleaning_pipeline = []
                st.session_state.cleaned_df = self.original_df.copy()
                st.success("✅ Pipeline reseteado")
                st.rerun()
    
    def render_progress_tab(self):
        """Renderizar tab con progreso del Data Cleaner"""
        st.subheader("🧹 Data Cleaner Progress")
        
        # Resumen del dataset actual
        original_shape = self.original_df.shape
        current_shape = st.session_state.cleaned_df.shape
        
        # Métricas en columnas
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("📊 Filas Originales", f"{original_shape[0]:,}")
        with col2:
            st.metric("📊 Filas Actuales", f"{current_shape[0]:,}")
        with col3:
            st.metric("📋 Columnas Originales", original_shape[1])
        with col4:
            st.metric("📋 Columnas Actuales", current_shape[1])
        
        st.markdown("---")
        
        # Pipeline steps
        if st.session_state.cleaning_pipeline:
            st.markdown("### 🔄 Pasos Aplicados:")
            for i, step in enumerate(st.session_state.cleaning_pipeline, 1):
                st.write(f"**{i}.** {step['step'].title()}")
                if 'details' in step:
                    st.write(f"   - {step['details']}")
        else:
            st.info("No se han aplicado pasos de limpieza aún.")
        
        st.markdown("---")
        
        # Botón para limpiar todo
        col1, col2 = st.columns([1, 4])
        with col1:
            if st.button("🗑️ Limpiar Todo", key="clear_all"):
                st.session_state.cleaned_df = self.original_df.copy()
                st.session_state.cleaning_pipeline = []
                st.rerun()
        with col2:
            st.write("Esto reiniciará todos los cambios aplicados al dataset.")
    
    # Métodos auxiliares
    def detect_outliers(self, column: str, method: str, threshold: Optional[float] = None) -> np.ndarray:
        """Detectar outliers usando diferentes métodos"""
        data = st.session_state.cleaned_df[column].dropna()
        
        if method == "iqr":
            Q1 = data.quantile(0.25)
            Q3 = data.quantile(0.75)
            IQR = Q3 - Q1
            lower = Q1 - 1.5 * IQR
            upper = Q3 + 1.5 * IQR
            return (st.session_state.cleaned_df[column] < lower) | (st.session_state.cleaned_df[column] > upper)
        
        elif method == "zscore":
            z_scores = np.abs(scipy_stats.zscore(data))
            outliers_idx = data.index[z_scores > threshold]
            mask = st.session_state.cleaned_df.index.isin(outliers_idx)
            return mask
        
        elif method == "isolation_forest":
            iso_forest = IsolationForest(contamination=threshold, random_state=42)
            outliers = iso_forest.fit_predict(data.values.reshape(-1, 1))
            outliers_idx = data.index[outliers == -1]
            mask = st.session_state.cleaned_df.index.isin(outliers_idx)
            return mask
        
        return np.zeros(len(st.session_state.cleaned_df), dtype=bool)
    
    def plot_outliers(self, column: str, outliers_mask: np.ndarray):
        """Crear visualización de outliers"""
        fig = make_subplots(rows=1, cols=2, 
                           subplot_titles=('Boxplot', 'Histogram'))
        
        data = st.session_state.cleaned_df[column]
        
        # Boxplot
        fig.add_trace(
            go.Box(y=data, name=column, boxpoints='outliers'),
            row=1, col=1
        )
        
        # Histogram
        fig.add_trace(
            go.Histogram(x=data, name='Normal', opacity=0.7),
            row=1, col=2
        )
        
        fig.add_trace(
            go.Histogram(x=data[outliers_mask], name='Outliers', opacity=0.7),
            row=1, col=2
        )
        
        fig.update_layout(height=400, showlegend=True)
        return fig
    
    def apply_outlier_treatment(self, column: str, outliers_mask: np.ndarray, treatment: str, mode: str = "applied") -> List[str]:
        """Aplicar tratamiento de outliers"""
        code_lines = []
        
        try:
            if treatment == "remove":
                code_lines.append(f"# Eliminar outliers de '{column}'")
                code_lines.append(f"outliers_mask = # ... (lógica de detección)")
                code_lines.append(f"df = df[~outliers_mask]")
                
                # Solo aplicar si está en modo aplicado
                if mode == "applied":
                    st.session_state.cleaned_df = st.session_state.cleaned_df[~outliers_mask]
                
            elif treatment == "cap":
                Q1 = st.session_state.cleaned_df[column].quantile(0.25)
                Q3 = st.session_state.cleaned_df[column].quantile(0.75)
                IQR = Q3 - Q1
                lower = Q1 - 1.5 * IQR
                upper = Q3 + 1.5 * IQR
                
                code_lines.append(f"# Capping de outliers en '{column}'")
                code_lines.append(f"Q1 = df['{column}'].quantile(0.25)")
                code_lines.append(f"Q3 = df['{column}'].quantile(0.75)")
                code_lines.append(f"IQR = Q3 - Q1")
                code_lines.append(f"lower = Q1 - 1.5 * IQR")
                code_lines.append(f"upper = Q3 + 1.5 * IQR")
                code_lines.append(f"df['{column}'] = df['{column}'].clip(lower, upper)")
                
                # Solo aplicar si está en modo aplicado
                if mode == "applied":
                    st.session_state.cleaned_df[column] = st.session_state.cleaned_df[column].clip(lower, upper)
                
            elif treatment == "log_transform":
                # Asegurar valores positivos
                min_val = st.session_state.cleaned_df[column].min()
                shift_val = 0
                if min_val <= 0:
                    shift_val = abs(min_val) + 1
                    code_lines.append(f"# Shift para valores positivos")
                    code_lines.append(f"df['{column}'] = df['{column}'] + {shift_val}")
                
                code_lines.append(f"# Transformación logarítmica de '{column}'")
                code_lines.append(f"df['{column}'] = np.log1p(df['{column}'])")
                
                # Solo aplicar si está en modo aplicado
                if mode == "applied":
                    if shift_val > 0:
                        st.session_state.cleaned_df[column] = st.session_state.cleaned_df[column] + shift_val
                    st.session_state.cleaned_df[column] = np.log1p(st.session_state.cleaned_df[column])
                
            return code_lines
            
        except Exception as e:
            st.error(f"Error aplicando tratamiento: {str(e)}")
            return []
    
    def apply_scaling(self, columns: List[str], method: str, mode: str = "applied") -> List[str]:
        """Aplicar scaling a columnas numéricas"""
        code_lines = []
        
        try:
            if method == "standard":
                scaler = StandardScaler()
                code_lines.append("from sklearn.preprocessing import StandardScaler")
                code_lines.append("scaler = StandardScaler()")
                
            elif method == "minmax":
                scaler = MinMaxScaler()
                code_lines.append("from sklearn.preprocessing import MinMaxScaler")
                code_lines.append("scaler = MinMaxScaler()")
                
            elif method == "robust":
                scaler = RobustScaler()
                code_lines.append("from sklearn.preprocessing import RobustScaler")
                code_lines.append("scaler = RobustScaler()")
            
            code_lines.append(f"columns_to_scale = {columns}")
            code_lines.append("scaled_data = scaler.fit_transform(df[columns_to_scale])")
            code_lines.append("df[columns_to_scale] = scaled_data")
            
            # Solo aplicar si está en modo aplicado
            if mode == "applied":
                scaled_data = scaler.fit_transform(st.session_state.cleaned_df[columns])
                st.session_state.cleaned_df[columns] = scaled_data
            
            return code_lines
            
        except Exception as e:
            st.error(f"Error aplicando scaling: {str(e)}")
            return []
    
    def apply_encoding(self, column: str, method: str, mode: str = "applied") -> List[str]:
        """Aplicar encoding a columna categórica"""
        code_lines = []
        
        try:
            if method == "label":
                code_lines.append("from sklearn.preprocessing import LabelEncoder")
                code_lines.append("le = LabelEncoder()")
                code_lines.append(f"df['{column}_encoded'] = le.fit_transform(df['{column}'])")
                
                # Solo aplicar si está en modo aplicado
                if mode == "applied":
                    le = LabelEncoder()
                    st.session_state.cleaned_df[f"{column}_encoded"] = le.fit_transform(st.session_state.cleaned_df[column])
                
            elif method == "onehot":
                code_lines.append(f"dummies = pd.get_dummies(df['{column}'], prefix='{column}')")
                code_lines.append("df = pd.concat([df, dummies], axis=1)")
                
                # Solo aplicar si está en modo aplicado
                if mode == "applied":
                    dummies = pd.get_dummies(st.session_state.cleaned_df[column], prefix=column)
                    st.session_state.cleaned_df = pd.concat([st.session_state.cleaned_df, dummies], axis=1)
                
            elif method == "frequency":
                code_lines.append(f"freq_map = df['{column}'].value_counts().to_dict()")
                code_lines.append(f"df['{column}_freq'] = df['{column}'].map(freq_map)")
                
                # Solo aplicar si está en modo aplicado
                if mode == "applied":
                    freq_map = st.session_state.cleaned_df[column].value_counts().to_dict()
                    st.session_state.cleaned_df[f"{column}_freq"] = st.session_state.cleaned_df[column].map(freq_map)
            
            return code_lines
            
        except Exception as e:
            st.error(f"Error aplicando encoding: {str(e)}")
            return []
    
    def plot_scaling_comparison(self, column: str):
        """Comparar distribución antes/después del scaling"""
        fig = make_subplots(rows=1, cols=2, 
                           subplot_titles=('Original', 'Scaled'))
        
        # Original
        original_data = self.original_df[column] if column in self.original_df.columns else []
        if len(original_data) > 0:
            fig.add_trace(
                go.Histogram(x=original_data, name='Original', opacity=0.7),
                row=1, col=1
            )
        
        # Scaled
        if column in st.session_state.cleaned_df.columns:
            scaled_data = st.session_state.cleaned_df[column]
            fig.add_trace(
                go.Histogram(x=scaled_data, name='Scaled', opacity=0.7),
                row=1, col=2
            )
        
        fig.update_layout(height=400, showlegend=False)
        return fig
    
    def create_automatic_features(self, feature_options: List[str], local_vars: dict, mode: str = "applied") -> List[str]:
        """Crear features automáticos según las opciones seleccionadas"""
        code_lines = []
        
        try:
            if "Interacciones numéricas (multiplicación)" in feature_options:
                interaction_cols = local_vars.get('interaction_cols', [])
                if len(interaction_cols) >= 2:
                    for i in range(len(interaction_cols)):
                        for j in range(i+1, len(interaction_cols)):
                            col1, col2 = interaction_cols[i], interaction_cols[j]
                            new_col = f"{col1}_x_{col2}"
                            code_lines.append(f"df['{new_col}'] = df['{col1}'] * df['{col2}']")
                            
                            # Solo aplicar si está en modo aplicado
                            if mode == "applied":
                                st.session_state.cleaned_df[new_col] = (
                                    st.session_state.cleaned_df[col1] * st.session_state.cleaned_df[col2]
                                )
            
            if "Ratios entre variables" in feature_options and len(self.numeric_cols) >= 2:
                col1, col2 = self.numeric_cols[0], self.numeric_cols[1]
                new_col = f"{col1}_div_{col2}"
                code_lines.append(f"df['{new_col}'] = df['{col1}'] / (df['{col2}'] + 1e-8)")
                
                # Solo aplicar si está en modo aplicado
                if mode == "applied":
                    st.session_state.cleaned_df[new_col] = (
                        st.session_state.cleaned_df[col1] / (st.session_state.cleaned_df[col2] + 1e-8)
                    )
            
            if "Binning de variables continuas" in feature_options:
                binning_col = local_vars.get('binning_col')
                n_bins = local_vars.get('n_bins', 5)
                if binning_col:
                    code_lines.append(f"df['{binning_col}_binned'] = pd.cut(df['{binning_col}'], bins={n_bins})")
                    
                    # Solo aplicar si está en modo aplicado
                    if mode == "applied":
                        st.session_state.cleaned_df[f"{binning_col}_binned"] = pd.cut(
                            st.session_state.cleaned_df[binning_col], 
                            bins=n_bins, 
                            labels=[f"Bin_{i}" for i in range(n_bins)]
                        )
            
            return code_lines
            
        except Exception as e:
            st.error(f"Error creando features: {str(e)}")
            return []
    
    def run_data_validation(self, validation_rules: List) -> Tuple[Dict[str, List[str]], List[str]]:
        """Ejecutar reglas de validación"""
        results = {}
        code_lines = ["# Validación de calidad de datos", "import pandas as pd", "import numpy as np", ""]
        
        for rule in validation_rules:
            rule_type = rule[0]
            
            if rule_type == "non_negative":
                columns = rule[1]
                errors = []
                for col in columns:
                    negative_count = (st.session_state.cleaned_df[col] < 0).sum()
                    if negative_count > 0:
                        errors.append(f"Columna '{col}' tiene {negative_count} valores negativos")
                    code_lines.append(f"# Validar valores no negativos en '{col}'")
                    code_lines.append(f"negative_count = (df['{col}'] < 0).sum()")
                    code_lines.append(f"print(f'Columna {col} tiene {{negative_count}} valores negativos')")
                results["Valores no negativos"] = errors
            
            elif rule_type == "range":
                col, min_val, max_val = rule[1], rule[2], rule[3]
                errors = []
                out_of_range = ((st.session_state.cleaned_df[col] < min_val) | 
                               (st.session_state.cleaned_df[col] > max_val)).sum()
                if out_of_range > 0:
                    errors.append(f"Columna '{col}' tiene {out_of_range} valores fuera del rango [{min_val}, {max_val}]")
                code_lines.append(f"# Validar rango en '{col}'")
                code_lines.append(f"out_of_range = ((df['{col}'] < {min_val}) | (df['{col}'] > {max_val})).sum()")
                code_lines.append(f"print(f'Columna {col} tiene {{out_of_range}} valores fuera del rango [{min_val}, {max_val}]')")
                results["Rango de valores"] = errors
            
            elif rule_type == "unique":
                columns = rule[1]
                errors = []
                for col in columns:
                    duplicates = st.session_state.cleaned_df[col].duplicated().sum()
                    if duplicates > 0:
                        errors.append(f"Columna '{col}' tiene {duplicates} valores duplicados")
                    code_lines.append(f"# Validar valores únicos en '{col}'")
                    code_lines.append(f"duplicates = df['{col}'].duplicated().sum()")
                    code_lines.append(f"print(f'Columna {col} tiene {{duplicates}} valores duplicados')")
                results["Valores únicos"] = errors
        
        return results, code_lines
    
    def generate_full_pipeline_code(self) -> str:
        """Generar código Python completo del pipeline"""
        code_lines = [
            "# Pipeline de Limpieza de Datos Generado Automáticamente",
            f"# Generado el: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "import pandas as pd",
            "import numpy as np",
            "from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler, LabelEncoder",
            "from sklearn.impute import KNNImputer",
            "from sklearn.ensemble import IsolationForest",
            "",
            "def clean_data(df):",
            "    \"\"\"Función principal de limpieza de datos\"\"\"",
            "    df_clean = df.copy()",
            ""
        ]
        
        # Agregar cada paso del pipeline
        for step in st.session_state.cleaning_pipeline:
            code_lines.append(f"    # {step['step'].upper()}: {step.get('column', 'N/A')}")
            step_code = step['code'].replace('\n', '\n    ')
            code_lines.append(f"    {step_code}")
            code_lines.append("")
        
        code_lines.extend([
            "    return df_clean",
            "",
            "# Uso de la función:",
            "# df_cleaned = clean_data(df_original)"
        ])
        
        return '\n'.join(code_lines)


def render_data_cleaner_tab(df: pd.DataFrame):
    """Función principal para usar desde la aplicación"""
    if df is None or df.empty:
        st.error("❌ No hay datos cargados para limpiar")
        return
    
    try:
        cleaner = DataCleaner(df)
        cleaner.render()
    except Exception as e:
        st.error(f"❌ Error en el módulo Data Cleaner: {str(e)}")
        st.info("💡 Intenta cargar un dataset diferente o contacta al administrador")