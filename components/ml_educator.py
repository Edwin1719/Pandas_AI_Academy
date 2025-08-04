"""
🤖 ML Educativo - Módulo para aprendizaje de Machine Learning
Funcionalidades:
- Entrenamiento automático de modelos
- Comparación de algoritmos
- Visualizaciones interactivas
- Generación de código
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import Optional, Tuple, Any
import warnings
warnings.filterwarnings('ignore')

class MLEducator:
    """Clase principal para el módulo ML Educativo"""
    
    def __init__(self, df: pd.DataFrame):
        # Detectar si hay datos limpios disponibles del Data Cleaner
        if 'cleaned_df' in st.session_state and st.session_state.cleaned_df is not None:
            # Usar datos limpios si están disponibles
            self.df = st.session_state.cleaned_df.copy()
            self.data_source = "cleaned"
            self.original_df = df  # Mantener referencia al original
        else:
            # Usar datos originales
            self.df = df
            self.data_source = "original"
            self.original_df = df
        
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Inicializar variables de session state"""
        if 'ml_models_cache' not in st.session_state:
            st.session_state.ml_models_cache = {}
        if 'ml_training_complete' not in st.session_state:
            st.session_state.ml_training_complete = False
    
    @st.cache_resource
    def import_pycaret_classification():
        """Cache para importación de PyCaret clasificación"""
        try:
            import pycaret.classification as pc
            return True, pc
        except ImportError:
            return False, None
    
    @st.cache_resource
    def import_pycaret_regression():
        """Cache para importación de PyCaret regresión"""
        try:
            import pycaret.regression as pr
            return True, pr
        except ImportError:
            return False, None
    
    def detect_problem_type(self, target_col: str) -> Tuple[bool, str]:
        """Detectar si es clasificación o regresión con lógica mejorada"""
        # Obtener información de la columna
        dtype = self.df[target_col].dtype
        unique_values = self.df[target_col].nunique()
        sample_values = self.df[target_col].dropna().unique()[:10]
        
        # Clasificación si es categórica
        if dtype == 'object':
            return True, "Clasificación"
        
        # Mejorar detección para variables numéricas
        # Verificar si son valores enteros pequeños típicos de categorías
        if unique_values <= 5:
            # Si son pocos valores únicos, verificar si parecen categorías
            if all(isinstance(val, (int, float)) and val == int(val) for val in sample_values if not pd.isna(val)):
                # Si todos son enteros pequeños (0-20), probablemente clasificación
                if all(0 <= val <= 20 for val in sample_values if not pd.isna(val)):
                    return True, "Clasificación (detectado: pocos valores enteros)"
        
        # Para variables como 'cantidad', 'precio', etc., considerar contexto
        col_lower = target_col.lower()
        regression_keywords = ['precio', 'price', 'costo', 'cost', 'monto', 'amount', 'valor', 'value', 
                              'total', 'suma', 'utilidad', 'profit', 'ingreso', 'income']
        
        # Si el nombre sugiere regresión, preferir regresión aunque tenga pocos valores
        if any(keyword in col_lower for keyword in regression_keywords):
            return False, "Regresión (detectado por contexto semántico)"
        
        # Si es 'cantidad' y tiene valores pequeños, es ambiguo - preferir regresión
        if 'cantidad' in col_lower or 'quantity' in col_lower:
            return False, "Regresión (cantidad: variable continua)"
        
        # Umbral más conservador para clasificación
        if unique_values < 5:
            return True, "Clasificación"
        else:
            return False, "Regresión"
    
    def validate_data(self, target_col: str) -> Tuple[bool, str]:
        """Validar que los datos sean apropiados para ML"""
        if len(self.df) < 10:
            return False, "El dataset debe tener al menos 10 filas"
        
        if self.df[target_col].isnull().sum() / len(self.df) > 0.5:
            return False, f"La variable objetivo '{target_col}' tiene demasiados valores faltantes"
        
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        if target_col in numeric_cols:
            numeric_cols.remove(target_col)
        
        if len(numeric_cols) < 1:
            return False, "Se necesita al menos una variable numérica predictora"
        
        return True, "Datos válidos"
    
    @st.cache_data(ttl=300)  # Cache por 5 minutos
    def setup_ml_experiment(_self, target_col: str, is_classification: bool):
        """Setup del experimento ML con cache"""
        try:
            if is_classification:
                success, pycaret_module = MLEducator.import_pycaret_classification()
                if not success:
                    raise ImportError("No se pudo importar PyCaret para clasificación")
                setup = pycaret_module.setup
            else:
                success, pycaret_module = MLEducator.import_pycaret_regression()
                if not success:
                    raise ImportError("No se pudo importar PyCaret para regresión")
                setup = pycaret_module.setup
            
            # Intentar setup con diferentes versiones
            try:
                # PyCaret 3.x
                setup_result = setup(
                    _self.df, 
                    target=target_col, 
                    session_id=123,
                    train_size=0.8
                )
                return True, "Setup completado (PyCaret 3.x)"
            except TypeError:
                # PyCaret 2.x
                setup_result = setup(
                    data=_self.df, 
                    target=target_col, 
                    session_id=123,
                    train_size=0.8,
                    silent=True
                )
                return True, "Setup completado (PyCaret 2.x)"
                
        except Exception as e:
            return False, str(e)
    
    def compare_models_safe(self, is_classification: bool):
        """Comparar modelos con manejo de errores"""
        try:
            if is_classification:
                success, pycaret_module = MLEducator.import_pycaret_classification()
                if not success:
                    return None, "No se pudo importar PyCaret para clasificación"
                compare_models = pycaret_module.compare_models
            else:
                success, pycaret_module = MLEducator.import_pycaret_regression()
                if not success:
                    return None, "No se pudo importar PyCaret para regresión"
                compare_models = pycaret_module.compare_models
            
            # Intentar con diferentes configuraciones
            try:
                # Configuración completa
                best_models = compare_models(
                    include=['lr', 'rf', 'dt', 'nb', 'svm'] if is_classification 
                    else ['lr', 'rf', 'dt', 'huber', 'ridge'],
                    sort='Accuracy' if is_classification else 'MAE',
                    n_select=5
                )
                return best_models, "Comparación completa"
            except Exception:
                try:
                    # Configuración simple
                    best_models = compare_models(
                        include=['lr', 'rf', 'dt'] if is_classification 
                        else ['lr', 'rf', 'dt'],
                        sort='Accuracy' if is_classification else 'MAE'
                    )
                    return best_models, "Comparación simple"
                except Exception:
                    # Fallback - crear modelo único
                    return None, "No se pudo comparar modelos"
                    
        except Exception as e:
            return None, str(e)
    
    def finalize_model_safe(self, best_models, is_classification: bool):
        """Finalizar modelo con manejo de errores"""
        try:
            if is_classification:
                success, pycaret_module = MLEducator.import_pycaret_classification()
                if not success:
                    return None, "No se pudo importar PyCaret para clasificación"
                finalize_model = pycaret_module.finalize_model
                create_model = pycaret_module.create_model
            else:
                success, pycaret_module = MLEducator.import_pycaret_regression()
                if not success:
                    return None, "No se pudo importar PyCaret para regresión"
                finalize_model = pycaret_module.finalize_model
                create_model = pycaret_module.create_model
            
            if best_models is not None:
                # Determinar tipo de retorno
                if hasattr(best_models, 'iloc'):
                    # DataFrame
                    best_model = finalize_model(best_models.iloc[0])
                elif isinstance(best_models, list):
                    # Lista
                    best_model = finalize_model(best_models[0])
                elif hasattr(best_models, 'fit'):
                    # Modelo individual
                    best_model = finalize_model(best_models)
                else:
                    # Crear modelo simple
                    base_model = create_model('lr')
                    best_model = finalize_model(base_model)
            else:
                # Crear modelo simple como fallback
                base_model = create_model('lr')
                best_model = finalize_model(base_model)
                
            return best_model, f"Modelo finalizado: {type(best_model).__name__}"
            
        except Exception as e:
            return None, str(e)
    
    def get_feature_importance(self, model, target_col: str):
        """Obtener feature importance del modelo con debugging mejorado"""
        try:
            # Obtener nombres de características numéricas
            numeric_features = self.df.select_dtypes(include=[np.number]).columns.tolist()
            if target_col in numeric_features:
                numeric_features.remove(target_col)
            
            # Obtener características categóricas
            categorical_features = self.df.select_dtypes(include=['object']).columns.tolist()
            all_features = numeric_features + categorical_features
            
            importance_scores = None
            feature_names = None
            model_info = f"Tipo de modelo: {type(model).__name__}"
            
            # Debug: Mostrar información del modelo
            st.info(f"🔍 Analizando {model_info}")
            
            # Método 1: Intentar extraer del modelo PyCaret
            try:
                # Si es un pipeline de PyCaret, extraer el modelo final
                if hasattr(model, 'steps') and len(model.steps) > 0:
                    final_estimator = model.steps[-1][1]
                    st.info(f"📊 Modelo final en pipeline: {type(final_estimator).__name__}")
                    
                    if hasattr(final_estimator, 'feature_importances_'):
                        importance_scores = final_estimator.feature_importances_
                        feature_names = all_features[:len(importance_scores)]
                    elif hasattr(final_estimator, 'coef_'):
                        coef = final_estimator.coef_
                        if len(coef.shape) > 1:
                            importance_scores = np.abs(coef).mean(axis=0)
                        else:
                            importance_scores = np.abs(coef)
                        feature_names = all_features[:len(importance_scores)]
                
                # Método directo si no es pipeline
                elif hasattr(model, 'feature_importances_'):
                    importance_scores = model.feature_importances_
                    feature_names = all_features[:len(importance_scores)]
                
                elif hasattr(model, 'coef_'):
                    coef = model.coef_
                    if len(coef.shape) > 1:
                        importance_scores = np.abs(coef).mean(axis=0)
                    else:
                        importance_scores = np.abs(coef)
                    feature_names = all_features[:len(importance_scores)]
                
                # Método alternativo: usar PyCaret directamente
                else:
                    try:
                        # Intentar con interpret_model de PyCaret
                        success, pycaret_module = MLEducator.import_pycaret_regression()
                        if success and hasattr(pycaret_module, 'interpret_model'):
                            # Esto podría no funcionar siempre, pero vale la pena intentar
                            interpretation = pycaret_module.interpret_model(model, plot='summary', save=False)
                            if interpretation is not None:
                                st.info("✅ Usando interpretación de PyCaret")
                    except Exception as e:
                        st.warning(f"No se pudo usar interpret_model: {str(e)}")
                
            except Exception as e:
                st.warning(f"Error al extraer importancia: {str(e)}")
            
            # Verificar si obtuvimos resultados válidos
            if importance_scores is not None and feature_names is not None:
                # Convertir a porcentajes para mejor interpretación
                total_importance = sum(abs(score) for score in importance_scores)
                if total_importance > 0:
                    # Normalizar a porcentajes
                    importance_percentages = [(abs(score) / total_importance) * 100 for score in importance_scores]
                    st.info(f"✅ Importancias calculadas y normalizadas a porcentajes")
                else:
                    # Si todas son 0, usar correlaciones como fallback
                    st.warning("⚠️ Todas las importancias son 0. Usando correlaciones como alternativa...")
                    correlation_data = self.calculate_correlation_importance(target_col, all_features)
                    if correlation_data:
                        return correlation_data
                    return None
                
                # Crear datos con porcentajes
                importance_data = list(zip(feature_names, importance_percentages))
                importance_data.sort(key=lambda x: x[1], reverse=True)
                
                # Filtrar solo features significativas (>1% de importancia)
                significant_features = [(name, imp) for name, imp in importance_data if imp >= 1.0]
                
                if len(significant_features) == 0:
                    # Si ninguna supera 1%, tomar al menos las top 3
                    significant_features = importance_data[:3]
                    st.info(f"📊 Ninguna variable supera 1% de importancia. Mostrando las 3 más relevantes")
                else:
                    st.success(f"🎯 El algoritmo identifica {len(significant_features)} variables significativas (>1% importancia)")
                
                return significant_features
            
            # Fallback: calcular importancia por correlación
            st.info("🔄 Usando método alternativo: correlación con variable objetivo")
            return self.calculate_correlation_importance(target_col, all_features)
            
        except Exception as e:
            st.error(f"Error completo en get_feature_importance: {str(e)}")
            return None
    
    def calculate_correlation_importance(self, target_col: str, all_features: list):
        """Calcular importancia basada en correlación como fallback"""
        try:
            # Solo usar features numéricas para correlación
            numeric_features = [f for f in all_features if f in self.df.select_dtypes(include=[np.number]).columns]
            
            if len(numeric_features) == 0:
                return None
            
            correlations = []
            for feature in numeric_features:
                corr = abs(self.df[feature].corr(self.df[target_col]))
                if not pd.isna(corr):
                    correlations.append((feature, corr))
            
            if correlations:
                correlations.sort(key=lambda x: x[1], reverse=True)
                
                # Convertir correlaciones a porcentajes para consistencia
                total_correlation = sum(abs(corr) for _, corr in correlations)
                if total_correlation > 0:
                    correlation_percentages = [(name, (abs(corr) / total_correlation) * 100) 
                                             for name, corr in correlations]
                    
                    # Filtrar correlaciones significativas (>5% en este caso)
                    significant_correlations = [(name, perc) for name, perc in correlation_percentages if perc >= 5.0]
                    
                    if len(significant_correlations) == 0:
                        significant_correlations = correlation_percentages[:3]  # Al menos las top 3
                    
                    st.success(f"✅ Usando correlaciones como medida de importancia ({len(significant_correlations)} variables significativas)")
                    return significant_correlations
                
                return correlations
            
            return None
            
        except Exception as e:
            st.error(f"Error calculando correlaciones: {str(e)}")
            return None
    
    def render_model_selection(self):
        """Renderizar selector de modelo"""
        st.subheader("🎯 Paso 1: Selecciona qué quieres predecir")
        
        # Obtener columnas disponibles
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = self.df.select_dtypes(include=['object']).columns.tolist()
        all_cols = numeric_cols + categorical_cols
        
        if not all_cols:
            st.error("❌ No hay columnas apropiadas para ML en este dataset")
            return None, None, None
        
        target_col = st.selectbox(
            "Columna objetivo (variable a predecir):", 
            options=all_cols,
            help="Selecciona la columna que quieres que el modelo aprenda a predecir"
        )
        
        if target_col:
            # Detectar tipo de problema automáticamente
            auto_classification, auto_problem_type = self.detect_problem_type(target_col)
            
            # Mostrar detección automática
            st.info(f"🤖 **Detección automática:** {auto_problem_type}")
            
            # Opción de override manual
            with st.expander("⚙️ Configuración avanzada (opcional)"):
                st.markdown("Si la detección automática no es correcta, puedes cambiarla manualmente:")
                
                manual_override = st.radio(
                    "¿Quieres cambiar el tipo de problema?",
                    options=["Usar detección automática", "Forzar Clasificación", "Forzar Regresión"],
                    index=0,
                    help="La detección automática analiza el tipo de datos y contexto semántico"
                )
                
                if manual_override == "Forzar Clasificación":
                    is_classification, problem_type = True, "Clasificación (manual)"
                    st.success("🔧 Override: Forzando clasificación")
                elif manual_override == "Forzar Regresión":
                    is_classification, problem_type = False, "Regresión (manual)"
                    st.success("🔧 Override: Forzando regresión")
                else:
                    is_classification, problem_type = auto_classification, auto_problem_type
                
                # Mostrar información de la variable objetivo
                col_info = {
                    'Tipo de datos': str(self.df[target_col].dtype),
                    'Valores únicos': self.df[target_col].nunique(),
                    'Valores de muestra': list(self.df[target_col].dropna().unique()[:5])
                }
                st.json(col_info)
            
            st.info(f"📊 **Tipo final seleccionado:** {problem_type}")
            
            # Validar datos
            is_valid, validation_msg = self.validate_data(target_col)
            if not is_valid:
                st.error(f"❌ {validation_msg}")
                return None, None, None
            else:
                st.success(f"✅ {validation_msg}")
            
            return target_col, is_classification, problem_type
        
        return None, None, None
    
    def render_training_controls(self, target_col: str, is_classification: bool):
        """Renderizar controles de entrenamiento"""
        col1, col2 = st.columns(2)
        
        with col1:
            train_models = st.button("🚀 Entrenar Modelos Automáticamente", type="primary")
        
        with col2:
            show_code = st.checkbox("📝 Mostrar código generado", value=True)
        
        return train_models, show_code
    
    def render_training_process(self, target_col: str, is_classification: bool, show_code: bool):
        """Renderizar proceso de entrenamiento"""
        with st.spinner("🔄 Entrenando múltiples modelos... (esto puede tomar 1-2 minutos)"):
            
            # Guardar información en session state
            st.session_state['ml_target_col'] = target_col
            st.session_state['ml_is_classification'] = is_classification
            st.session_state['ml_training_complete'] = False
            
            # Paso 1: Setup del experimento
            st.info("⚙️ Configurando experimento ML...")
            setup_success, setup_msg = self.setup_ml_experiment(target_col, is_classification)
            
            if not setup_success:
                st.error(f"❌ Error en setup: {setup_msg}")
                return False
            
            st.success("✅ Configuración completada")
            
            # Paso 2: Comparar modelos
            st.info("📊 Comparando múltiples algoritmos...")
            best_models, compare_msg = self.compare_models_safe(is_classification)
            
            # Mostrar resultados de comparación
            if best_models is not None:
                try:
                    if hasattr(best_models, 'shape') and len(best_models.shape) == 2:
                        st.subheader("📊 Comparación de Modelos")
                        st.markdown("**Los mejores algoritmos para tu problema:**")
                        st.dataframe(best_models, use_container_width=True)
                    else:
                        st.info("✅ Modelos entrenados exitosamente")
                except:
                    st.info("✅ Modelos entrenados exitosamente")
            else:
                st.info(f"ℹ️ {compare_msg}")
            
            # Explicación educativa
            with st.expander("🎓 ¿Qué significan estas métricas?"):
                if is_classification:
                    st.markdown("""
                    - **Accuracy**: % de predicciones correctas (más alto = mejor)
                    - **Precision**: De las predicciones positivas, % correctas
                    - **Recall**: % de casos positivos reales que encontró
                    - **F1**: Balance entre Precision y Recall
                    """)
                else:
                    st.markdown("""
                    - **MAE**: Error promedio absoluto (más bajo = mejor)
                    - **MSE**: Error cuadrático medio (más bajo = mejor)  
                    - **RMSE**: Raíz del error cuadrático (más bajo = mejor)
                    - **R2**: % de varianza explicada (más alto = mejor)
                    """)
            
            # Paso 3: Finalizar modelo
            st.info("🏆 Finalizando mejor modelo...")
            best_model, finalize_msg = self.finalize_model_safe(best_models, is_classification)
            
            if best_model is None:
                st.error(f"❌ Error finalizando modelo: {finalize_msg}")
                return False
            
            # Guardar modelo y marcar como completado
            st.session_state['ml_best_model'] = best_model
            st.session_state['ml_training_complete'] = True
            st.session_state['ml_show_code'] = show_code
            
            # Mostrar mensaje de éxito final
            st.success("🎉 ¡Entrenamiento completado exitosamente!")
            st.info(f"📊 Modelo final: {type(best_model).__name__}")
            
            return True
    
    def render_trained_model_results(self):
        """Renderizar resultados del modelo entrenado"""
        if not st.session_state.get('ml_training_complete', False) or 'ml_best_model' not in st.session_state:
            return
        
        st.markdown("---")
        st.subheader("🔍 Modelo Entrenado - Análisis de Resultados")
        
        best_model = st.session_state['ml_best_model']
        is_classification = st.session_state['ml_is_classification']
        target_col = st.session_state['ml_target_col']
        
        st.success(f"✅ Modelo disponible: {type(best_model).__name__}")
        st.info(f"🎯 Variable objetivo: {target_col} ({'Clasificación' if is_classification else 'Regresión'})")
        
        # Botones para visualización
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📈 Ver Feature Importance", key="feature_btn_persistent"):
                with st.spinner("Generando gráfico de importancia..."):
                    self.render_feature_importance(best_model, target_col, is_classification)
        
        with col2:
            if st.button("🎯 Ver Evaluación del Modelo", key="eval_btn_persistent"):
                with st.spinner("Generando gráfico de evaluación..."):
                    self.render_model_evaluation(best_model, is_classification)
        
        # Nueva sección de predicciones
        st.markdown("---")
        st.subheader("🔮 Probar Predicciones con Datos Personalizados")
        if st.checkbox("Activar predicciones personalizadas", key="enable_predictions"):
            self.render_custom_predictions(best_model, is_classification, target_col)
        
        # Mostrar código si estaba seleccionado
        if st.session_state.get('ml_show_code', False):
            self.render_generated_code(target_col, is_classification)
        
        # Botón para limpiar resultados
        if st.button("🗑️ Limpiar Resultados de ML"):
            self.clear_ml_results()
    
    def render_feature_importance(self, model, target_col: str, is_classification: bool):
        """Renderizar feature importance mejorado"""
        try:
            st.subheader("🔍 Feature Importance - Variables Más Importantes")
            
            # Obtener importancia de variables
            importance_data = self.get_feature_importance(model, target_col)
            
            if importance_data:
                import matplotlib.pyplot as plt
                
                # Usar todas las features significativas (no forzar número)
                num_features = len(importance_data)
                names, importances = zip(*importance_data)
                
                # Ajustar tamaño del gráfico según número de variables
                fig_height = max(6, num_features * 0.5)
                fig, ax = plt.subplots(figsize=(10, fig_height))
                
                bars = ax.barh(names, importances, color='lightcoral', edgecolor='darkred', alpha=0.8)
                ax.set_title(f"🔍 Variables Importantes Detectadas por el Algoritmo ({num_features} variables)", 
                           fontsize=16, fontweight='bold')
                ax.set_xlabel("Importancia (%)", fontsize=12)
                ax.grid(axis='x', alpha=0.3)
                
                # Mostrar porcentajes en las barras
                for bar, importance in zip(bars, importances):
                    ax.text(bar.get_width() + max(importances)*0.01, 
                           bar.get_y() + bar.get_height()/2, 
                           f'{importance:.1f}%', 
                           va='center', fontsize=10, fontweight='bold')
                
                plt.tight_layout()
                st.pyplot(fig)
                plt.close(fig)
                
                # Tabla con valores en porcentajes
                st.markdown("**📊 Ranking de Variables (según el algoritmo):**")
                importance_df = pd.DataFrame(importance_data, columns=['Variable', 'Importancia (%)'])
                importance_df['Importancia (%)'] = importance_df['Importancia (%)'].round(1)
                importance_df.index = importance_df.index + 1
                st.dataframe(importance_df, use_container_width=True)
                
                # Guardar para predicciones
                st.session_state['feature_importance'] = importance_data
                st.success("✅ Feature Importance generado exitosamente")
                
                # Explicación educativa
                with st.expander("🎓 ¿Cómo interpretar Feature Importance?", expanded=False):
                    st.markdown("""
                    **🔍 ¿Qué significa Feature Importance?**
                    - Indica qué tan **útil** es cada variable para hacer predicciones
                    - Valores más altos = mayor importancia
                    - Variables con importancia baja pueden eliminarse sin afectar el rendimiento
                    
                    **📈 Interpretación:**
                    - **>0.1**: Variable muy importante
                    - **0.05-0.1**: Importancia moderada
                    - **<0.05**: Importancia baja
                    
                    **🔧 Aplicación práctica:**
                    - Enfocarse en las variables top 5-10 para nuevas predicciones
                    - Eliminar variables con importancia <0.01 para simplificar el modelo
                    - Las variables importantes necesitan más atención en la recolección de datos
                    """)
                
            else:
                st.warning("⚠️ No se pudo extraer feature importance de este modelo")
                st.info("Algunos modelos no proporcionan feature importance directa")
                    
        except Exception as e:
            st.error(f"Error al generar feature importance: {str(e)}")
            st.info("Intenta con un modelo diferente (Random Forest suele funcionar mejor)")
    
    def render_model_evaluation(self, model, is_classification: bool):
        """Renderizar evaluación del modelo"""
        try:
            if is_classification:
                success, pycaret_module = MLEducator.import_pycaret_classification()
                if not success:
                    st.error("No se pudo importar PyCaret para clasificación")
                    return
                plot_model = pycaret_module.plot_model
            else:
                success, pycaret_module = MLEducator.import_pycaret_regression()
                if not success:
                    st.error("No se pudo importar PyCaret para regresión")
                    return
                plot_model = pycaret_module.plot_model
            
            plot_type = 'residuals' if not is_classification else 'confusion_matrix'
            
            try:
                plot_model(model, plot=plot_type, display_format='streamlit')
                st.success(f"✅ Gráfico de {'residuos' if not is_classification else 'matriz de confusión'} mostrado arriba")
            except:
                st.info("📊 Gráfico de evaluación generado internamente")
                
        except Exception as e:
            st.error(f"Error al generar evaluación: {str(e)}")
    
    def render_generated_code(self, target_col: str, is_classification: bool):
        """Renderizar código generado"""
        with st.expander("💻 Código Python Generado", expanded=False):
            code_template = f"""
# Configuración del experimento ML
from pycaret.{'classification' if is_classification else 'regression'} import *

# Setup del experimento (compatible con múltiples versiones)
try:
    # PyCaret 3.x
    exp = setup(df, target='{target_col}', session_id=123, train_size=0.8)
except TypeError:
    # PyCaret 2.x  
    exp = setup(data=df, target='{target_col}', session_id=123, train_size=0.8, silent=True)

# Comparar múltiples modelos
best_models = compare_models(
    include=['lr', 'rf', 'dt', 'nb', 'svm'] if {is_classification} else ['lr', 'rf', 'dt'],
    sort='Accuracy' if {is_classification} else 'MAE'
)

# Entrenar el mejor modelo
if hasattr(best_models, 'iloc'):
    best_model = finalize_model(best_models.iloc[0])
else:
    best_model = finalize_model(best_models)

# Hacer predicciones
predictions = predict_model(best_model)

# Visualizar resultados
plot_model(best_model, plot='feature')  # Feature importance
plot_model(best_model, plot='{"confusion_matrix" if is_classification else "residuals"}')
            """
            st.code(code_template, language='python')
    
    def clear_ml_results(self):
        """Limpiar resultados de ML"""
        keys_to_remove = ['ml_best_model', 'ml_training_complete', 'ml_target_col', 
                         'ml_is_classification', 'ml_show_code', 'ml_models_cache']
        
        for key in keys_to_remove:
            if key in st.session_state:
                del st.session_state[key]
        
        st.rerun()
    
    def render(self):
        """Método principal para renderizar la pestaña ML Educativo"""
        st.header("🤖 Machine Learning Educativo")
        
        # Indicador de fuente de datos
        if self.data_source == "cleaned":
            st.success("✅ **Usando datos limpios del Data Cleaner** - Mejores resultados esperados")
            
            # Mostrar resumen de transformaciones aplicadas
            if 'cleaning_pipeline' in st.session_state and st.session_state.cleaning_pipeline:
                with st.expander("🔍 Ver transformaciones aplicadas"):
                    st.write(f"**Total de pasos aplicados:** {len(st.session_state.cleaning_pipeline)}")
                    for i, step in enumerate(st.session_state.cleaning_pipeline, 1):
                        st.write(f"{i}. **{step['step'].title()}**: {step.get('column', step.get('columns', 'N/A'))}")
                    
                    # Comparación de dimensiones
                    original_shape = self.original_df.shape
                    cleaned_shape = self.df.shape
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("📊 Filas", f"{cleaned_shape[0]:,}", f"{cleaned_shape[0] - original_shape[0]:+,}")
                    with col2:
                        st.metric("📋 Columnas", cleaned_shape[1], f"{cleaned_shape[1] - original_shape[1]:+,}")
                    with col3:
                        missing_before = self.original_df.isnull().sum().sum()
                        missing_after = self.df.isnull().sum().sum()
                        st.metric("🔍 Valores Faltantes", missing_after, f"{missing_after - missing_before:+,}")
        else:
            st.info("ℹ️ **Usando datos originales** - Para mejores resultados, usa primero el Data Cleaner")
        
        st.markdown("""
        **Aprende Machine Learning de forma práctica con tus propios datos.**
        Entrena modelos automáticamente y entiende cómo funcionan.
        """)
        
        # Verificar columnas numéricas
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = self.df.select_dtypes(include=['object']).columns.tolist()
        
        if len(numeric_cols) == 0:
            st.warning("⚠️ Tu dataset necesita al menos una columna numérica para ML.")
            st.info("💡 Carga un dataset con columnas numéricas para usar esta funcionalidad.")
            return
        
        # Selector de objetivo
        target_col, is_classification, problem_type = self.render_model_selection()
        
        if target_col:
            # Controles de entrenamiento
            train_models, show_code = self.render_training_controls(target_col, is_classification)
            
            # Proceso de entrenamiento
            if train_models:
                try:
                    success = self.render_training_process(target_col, is_classification, show_code)
                    if success:
                        st.rerun()  # Recargar para mostrar resultados
                except ImportError:
                    st.error("📦 PyCaret no está instalado. Ejecuta: `pip install pycaret>=3.2.0`")
                    st.info("💡 Mientras tanto, puedes usar el Chat IA para análisis básicos.")
                except Exception as e:
                    st.error(f"❌ Error en ML: {str(e)}")
                    st.info("💡 Verifica que tu dataset tenga suficientes datos y columnas válidas.")
        
        # Mostrar resultados del modelo entrenado si existe
        self.render_trained_model_results()
    
    def render_custom_predictions(self, model, is_classification: bool, target_col: str):
        """Renderizar sección de predicciones personalizadas"""
        st.markdown("📝 **Instrucciones:** Ingresa valores para las variables más importantes y observa la predicción del modelo.")
        
        try:
            # Verificar si tenemos feature importance calculado
            if 'feature_importance' in st.session_state:
                importance_data = st.session_state['feature_importance']
                # Usar TODAS las features que el algoritmo considera significativas
                significant_features = [feat[0] for feat in importance_data]
                num_features = len(significant_features)
                
                st.success(f"🎯 Usando las **{num_features} variables** que el algoritmo considera significativas (>{1.0 if num_features > 3 else 0}% importancia)")
                
                # Mostrar importancia de las features seleccionadas
                if st.button("📊 Ver importancia de variables seleccionadas", key="show_selected_importance"):
                    st.markdown("**Variables significativas identificadas por el algoritmo:**")
                    selected_df = pd.DataFrame(importance_data, columns=['Variable', 'Importancia (%)'])
                    selected_df['Importancia (%)'] = selected_df['Importancia (%)'].round(1)
                    selected_df.index = selected_df.index + 1
                    st.dataframe(selected_df, use_container_width=True)
                
                feature_cols = significant_features
            else:
                # Fallback: usar todas las features si no hay feature importance
                feature_cols = [col for col in self.df.columns if col != target_col]
                st.info("💡 **Tip:** Haz clic en 'Ver Feature Importance' primero para optimizar las predicciones")
            
            # Clasificar features por tipo
            numeric_features = []
            categorical_features = []
            
            for col in feature_cols:
                if col in self.df.select_dtypes(include=[np.number]).columns:
                    numeric_features.append(col)
                elif col in self.df.select_dtypes(include=['object']).columns:
                    categorical_features.append(col)
            
            st.markdown("🔍 **Variables predictoras seleccionadas:**")
            
            # Crear inputs para cada característica
            user_input = {}
            
            # Organizar en columnas para mejor UI
            if len(feature_cols) > 0:
                n_cols = min(3, len(feature_cols))  # Máximo 3 columnas
                cols = st.columns(n_cols)
                
                for i, feature in enumerate(feature_cols):
                    with cols[i % n_cols]:
                        if feature in numeric_features:
                            # Input numérico con estadísticas del dataset
                            min_val = float(self.df[feature].min())
                            max_val = float(self.df[feature].max())
                            mean_val = float(self.df[feature].mean())
                            
                            user_input[feature] = st.number_input(
                                f"🔢 {feature}",
                                min_value=min_val * 0.5,  # Permitir valores fuera del rango original
                                max_value=max_val * 1.5,
                                value=mean_val,
                                help=f"Rango original: {min_val:.2f} - {max_val:.2f}"
                            )
                        
                        elif feature in categorical_features:
                            # Input categórico con valores únicos del dataset
                            unique_values = self.df[feature].dropna().unique().tolist()
                            user_input[feature] = st.selectbox(
                                f"🏷️ {feature}",
                                options=unique_values,
                                help=f"Valores disponibles en el dataset"
                            )
                
                # Información adicional sobre las variables
                if 'feature_importance' in st.session_state:
                    st.info("✨ Estas son las variables que más influyen en la predicción según el modelo entrenado")
                else:
                    st.warning("⚠️ Todas las variables están incluidas. Ejecuta 'Ver Feature Importance' para optimizar")
                
                # Botón de predicción
                if st.button("🔮 Realizar Predicción", key="predict_btn", type="primary"):
                    with st.spinner("Calculando predicción..."):
                        try:
                            # Crear DataFrame con los valores ingresados
                            input_df = pd.DataFrame([user_input])
                            
                            # Si estamos usando solo features importantes, necesitamos completar las faltantes  
                            all_features = [col for col in self.df.columns if col != target_col]
                            missing_features = [col for col in all_features if col not in input_df.columns]
                            
                            if missing_features:
                                st.info(f"ℹ️ Completando {len(missing_features)} variables adicionales con valores por defecto")
                                
                                # Agregar valores por defecto para features faltantes
                                for feature in missing_features:
                                    if feature in self.df.select_dtypes(include=[np.number]).columns:
                                        # Para numéricas: usar la mediana
                                        input_df[feature] = self.df[feature].median()
                                    elif feature in self.df.select_dtypes(include=['object']).columns:
                                        # Para categóricas: usar la moda (valor más frecuente)
                                        input_df[feature] = self.df[feature].mode().iloc[0] if len(self.df[feature].mode()) > 0 else self.df[feature].iloc[0]
                            
                            # Realizar predicción
                            if is_classification:
                                success, pycaret_module = MLEducator.import_pycaret_classification()
                                if success:
                                    prediction = pycaret_module.predict_model(model, data=input_df)
                                    prediction_proba = None
                                    try:
                                        prediction_proba = pycaret_module.predict_model(model, data=input_df, raw_score=True)
                                    except:
                                        pass
                                else:
                                    st.error("Error al importar PyCaret para clasificación")
                                    return
                            else:
                                success, pycaret_module = MLEducator.import_pycaret_regression()
                                if success:
                                    prediction = pycaret_module.predict_model(model, data=input_df)
                                else:
                                    st.error("Error al importar PyCaret para regresión")
                                    return
                            
                            # Mostrar resultados
                            st.markdown("---")
                            st.subheader("🎯 Resultado de la Predicción")
                            
                            # Mostrar valores ingresados
                            st.markdown("**📊 Valores ingresados:**")
                            input_display = pd.DataFrame([user_input]).T
                            input_display.columns = ['Valor']
                            st.dataframe(input_display, use_container_width=True)
                            
                            # Mostrar predicción
                            if 'prediction_label' in prediction.columns:
                                predicted_value = prediction['prediction_label'].iloc[0]
                            elif 'Label' in prediction.columns:
                                predicted_value = prediction['Label'].iloc[0]
                            else:
                                # Buscar la columna de predicción
                                pred_cols = [col for col in prediction.columns if 'pred' in col.lower() or col == target_col]
                                if pred_cols:
                                    predicted_value = prediction[pred_cols[0]].iloc[0]
                                else:
                                    predicted_value = prediction.iloc[0, -1]  # Última columna como fallback
                            
                            # Formatear resultado según el tipo de problema
                            if is_classification:
                                st.success(f"🏆 **Predicción:** {predicted_value}")
                                
                                # Mostrar probabilidades si están disponibles
                                if prediction_proba is not None:
                                    prob_cols = [col for col in prediction_proba.columns if col.startswith('Score_')]
                                    if prob_cols:
                                        st.markdown("**📊 Probabilidades por clase:**")
                                        proba_data = {}
                                        for col in prob_cols:
                                            class_name = col.replace('Score_', '')
                                            proba_data[class_name] = f"{prediction_proba[col].iloc[0]:.3f}"
                                        
                                        proba_df = pd.DataFrame([proba_data]).T
                                        proba_df.columns = ['Probabilidad']
                                        st.dataframe(proba_df, use_container_width=True)
                            else:
                                # Regresión
                                if isinstance(predicted_value, (int, float)):
                                    st.success(f"🏆 **Predicción:** {predicted_value:.4f}")
                                else:
                                    st.success(f"🏆 **Predicción:** {predicted_value}")
                                
                                # Contexto para regresión
                                actual_min = self.df[target_col].min()
                                actual_max = self.df[target_col].max()
                                actual_mean = self.df[target_col].mean()
                                
                                st.info(f"📊 **Contexto:** En el dataset original, {target_col} varía entre {actual_min:.2f} y {actual_max:.2f} (promedio: {actual_mean:.2f})")
                            
                            # Explicación educativa
                            if st.button("🎓 ¿Cómo funciona esta predicción?", key="show_prediction_explanation"):
                                st.markdown("""
                                **🤖 Proceso de predicción:**
                                1. **Entrada:** Los valores que ingresaste se convierten en un vector de características
                                2. **Procesamiento:** El modelo aplica los patrones aprendidos durante el entrenamiento
                                3. **Salida:** Genera una predicción basada en casos similares del dataset de entrenamiento
                                
                                **📊 Interpretación:**
                                - La predicción se basa en los **80% de datos de entrenamiento**
                                - El modelo **nunca vio** estos valores exactos antes
                                - La confianza depende de qué tan similares sean tus valores a los del entrenamiento
                                """)
                                
                                if is_classification:
                                    st.markdown("""
                                    **🏷️ Para Clasificación:**
                                    - El modelo asigna tu entrada a una **clase/categoría**
                                    - Las probabilidades muestran la **confianza** en cada clase
                                    - Probabilidad alta (>0.8) = predicción muy confiable
                                    """)
                                else:
                                    st.markdown("""
                                    **🔢 Para Regresión:**
                                    - El modelo predice un **valor numérico continuo**
                                    - Compara con el rango original para evaluar si es realista
                                    - Valores muy fuera del rango original pueden ser menos confiables
                                    """)
                        
                        except Exception as e:
                            st.error(f"Error al realizar predicción: {str(e)}")
                            st.info("Asegúrate de que todos los valores estén en rangos apropiados")
            
            else:
                st.warning("No hay características disponibles para hacer predicciones")
                
        except Exception as e:
            st.error(f"Error al configurar predicciones: {str(e)}")

# Función principal para usar desde la aplicación principal
def render_ml_educator_tab(df: pd.DataFrame):
    """Función principal para renderizar la pestaña ML Educativo"""
    if df is None or df.empty:
        st.error("❌ No hay datos cargados para ML")
        return
    
    # Crear instancia del educador ML
    ml_educator = MLEducator(df)
    
    # Renderizar la pestaña
    ml_educator.render()