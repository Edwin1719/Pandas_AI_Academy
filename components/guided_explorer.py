"""
🔍 Explorador Guiado - Módulo para análisis exploratorio paso a paso
Funcionalidades:
- Análisis EDA completo en 9 pasos
- Quiz interactivo con verificación automática
- Insights automáticos avanzados
- Recomendaciones personalizadas
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from typing import Dict, List, Any, Tuple
from scipy import stats as scipy_stats

class GuidedExplorer:
    """Clase principal para el módulo Explorador Guiado"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        self.categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Inicializar variables de session state"""
        if 'quiz_stats' not in st.session_state:
            st.session_state.quiz_stats = {'correct': 0, 'total': 0}
    
    def render_step1_data_overview(self):
        """Paso 1: Conociendo tus Datos"""
        st.subheader("📊 Paso 1: Conociendo tus Datos")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("📄 Filas", f"{self.df.shape[0]:,}")
            st.metric("📋 Columnas", self.df.shape[1])
            st.metric("💾 Memoria", f"{self.df.memory_usage(deep=True).sum() / 1024:.1f} KB")
            
            # Análisis de tipos
            st.markdown("**🔢 Tipos de Columnas:**")
            numeric_count = len(self.numeric_cols)
            categorical_count = len(self.categorical_cols)
            date_count = len(self.df.select_dtypes(include=['datetime']).columns)
            bool_count = len(self.df.select_dtypes(include=['bool']).columns)
            
            st.write(f"• Numéricas: {numeric_count}")
            st.write(f"• Categóricas: {categorical_count}")
            st.write(f"• Fechas: {date_count}")
            st.write(f"• Booleanas: {bool_count}")
        
        with col2:
            st.markdown("**💡 Código para obtener info básica:**")
            st.code("""
# Información básica del dataset
df.shape  # (filas, columnas)
df.dtypes  # tipos de datos
df.info()  # resumen completo
df.memory_usage(deep=True)  # uso de memoria
            """, language='python')
    
    def render_step2_data_quality(self):
        """Paso 2: Evaluación de Calidad de Datos"""
        st.subheader("🔍 Paso 2: Evaluación de Calidad de Datos")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Valores faltantes
            missing_data = self.df.isnull().sum()
            if missing_data.sum() > 0:
                st.warning(f"⚠️ Se encontraron {missing_data.sum()} valores faltantes")
                missing_df = missing_data[missing_data > 0].to_frame('Valores Faltantes')
                missing_df['% Faltantes'] = (missing_df['Valores Faltantes'] / len(self.df) * 100).round(2)
                st.dataframe(missing_df)
            else:
                st.success("✅ No se encontraron valores faltantes")
            
            # Duplicados
            duplicates = self.df.duplicated().sum()
            if duplicates > 0:
                st.warning(f"⚠️ Se encontraron {duplicates} filas duplicadas ({duplicates/len(self.df)*100:.1f}%)")
            else:
                st.success("✅ No se encontraron filas duplicadas")
        
        with col2:
            st.markdown("**💡 Código para verificar calidad:**")
            st.code("""
# Verificar valores faltantes
missing = df.isnull().sum()
missing_pct = (missing / len(df) * 100).round(2)

# Verificar duplicados
duplicates = df.duplicated().sum()

# Verificar tipos inconsistentes
df.dtypes
df.info()
            """, language='python')
    
    def render_step3_distributions(self):
        """Paso 3: Análisis de Distribuciones"""
        st.subheader("📈 Paso 3: Análisis de Distribuciones")
        
        if len(self.numeric_cols) > 0:
            selected_col = st.selectbox("📊 Selecciona una columna numérica para explorar:", self.numeric_cols)
            
            if selected_col:
                col1, col2 = st.columns(2)
                
                with col1:
                    # Estadísticas descriptivas
                    st.markdown(f"**📈 Estadísticas de {selected_col}:**")
                    basic_stats = self.df[selected_col].describe()
                    
                    # Agregar estadísticas adicionales
                    additional_stats = pd.Series({
                        'Varianza': self.df[selected_col].var(),
                        'Coef. Variación': self.df[selected_col].std() / self.df[selected_col].mean() if self.df[selected_col].mean() != 0 else 0,
                        'Asimetría': scipy_stats.skew(self.df[selected_col].dropna()),
                        'Curtosis': scipy_stats.kurtosis(self.df[selected_col].dropna()),
                        'Valores únicos': self.df[selected_col].nunique()
                    })
                    
                    combined_stats = pd.concat([basic_stats, additional_stats])
                    st.dataframe(combined_stats.to_frame('Valores'))
                    
                    # Histograma
                    fig = px.histogram(self.df, x=selected_col, nbins=30, 
                                     title=f'Distribución de {selected_col}')
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    st.markdown("**💡 Código usado:**")
                    st.code(f"""
# Estadísticas básicas
df['{selected_col}'].describe()

# Estadísticas adicionales
from scipy import stats as scipy_stats
print(f'Varianza: {{df["{selected_col}"].var():.2f}}')
print(f'Asimetría: {{scipy_stats.skew(df["{selected_col}"]):.2f}}')
print(f'Curtosis: {{scipy_stats.kurtosis(df["{selected_col}"]):.2f}}')

# Visualización
import plotly.express as px
fig = px.histogram(df, x='{selected_col}')
fig.show()
                    """, language='python')
                    
                    # Box plot para detectar outliers
                    fig_box = px.box(self.df, y=selected_col, 
                                    title=f'Box Plot - Detección de Outliers')
                    st.plotly_chart(fig_box, use_container_width=True)
    
    def render_step4_outliers(self):
        """Paso 4: Detección de Outliers"""
        st.subheader("🎯 Paso 4: Detección de Outliers")
        
        if len(self.numeric_cols) > 0:
            outliers_info = []
            
            for col in self.numeric_cols:
                Q1 = self.df[col].quantile(0.25)
                Q3 = self.df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outliers = self.df[(self.df[col] < lower_bound) | (self.df[col] > upper_bound)]
                outliers_count = len(outliers)
                
                if outliers_count > 0:
                    outliers_info.append({
                        'Columna': col,
                        'Outliers': outliers_count,
                        '% del total': f"{outliers_count/len(self.df)*100:.1f}%",
                        'Límite inferior': f"{lower_bound:.2f}",
                        'Límite superior': f"{upper_bound:.2f}"
                    })
            
            if outliers_info:
                st.warning("⚠️ Outliers detectados:")
                st.dataframe(pd.DataFrame(outliers_info))
            else:
                st.success("✅ No se detectaron outliers significativos")
            
            st.markdown("**💡 Código para detectar outliers:**")
            st.code("""
# Método IQR para detectar outliers
def detect_outliers(df, column):
    Q1 = df[column].quantile(0.25)
    Q3 = df[column].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    
    outliers = df[(df[column] < lower_bound) | 
                  (df[column] > upper_bound)]
    return outliers

# Aplicar a todas las columnas numéricas
for col in df.select_dtypes(include=[np.number]).columns:
    outliers = detect_outliers(df, col)
    print(f"{col}: {len(outliers)} outliers")
            """, language='python')
    
    def render_step5_correlations(self):
        """Paso 5: Análisis de Correlaciones"""
        st.subheader("🔗 Paso 5: Análisis de Correlaciones")
        
        if len(self.numeric_cols) >= 2:
            # Selector de columna objetivo
            st.markdown("**🎯 Selecciona una variable objetivo para análisis de correlación:**")
            target_col = st.selectbox(
                "Variable Objetivo:",
                self.numeric_cols,
                key="correlation_target",
                help="Selecciona la variable contra la cual analizar las correlaciones"
            )
            
            # Calcular correlaciones contra la variable objetivo
            corr_with_target = self.df[self.numeric_cols].corr()[target_col].drop(target_col)
            corr_with_target = corr_with_target.sort_values(key=abs, ascending=False)
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Gráfico de barras de correlaciones con la variable objetivo
                fig = px.bar(
                    x=corr_with_target.values,
                    y=corr_with_target.index,
                    orientation='h',
                    title=f"Correlaciones con {target_col}",
                    labels={'x': 'Correlación', 'y': 'Variables'},
                    color=corr_with_target.values,
                    color_continuous_scale='RdBu_r',
                    color_continuous_midpoint=0
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
                
                # Opción para mostrar matriz completa
                if st.checkbox("🔍 Mostrar matriz de correlación completa", key="show_full_matrix"):
                    corr_matrix = self.df[self.numeric_cols].corr()
                    fig_full = px.imshow(corr_matrix, 
                                       text_auto=True, 
                                       aspect="auto",
                                       title="Matriz de Correlaciones Completa",
                                       color_continuous_scale='RdBu_r')
                    st.plotly_chart(fig_full, use_container_width=True)
            
            with col2:
                # Análisis de correlaciones con el target
                st.markdown(f"**🔍 Correlaciones con {target_col}:**")
                
                if len(corr_with_target) > 0:
                    for var, corr_val in corr_with_target.items():
                        if abs(corr_val) > 0.1:  # Mostrar correlaciones significativas
                            strength = ""
                            if abs(corr_val) > 0.7:
                                strength = "Muy fuerte"
                            elif abs(corr_val) > 0.5:
                                strength = "Fuerte"
                            elif abs(corr_val) > 0.3:
                                strength = "Moderada"
                            else:
                                strength = "Débil"
                            
                            direction = "positiva" if corr_val > 0 else "negativa"
                            icon = "📈" if corr_val > 0 else "📉"
                            
                            st.write(f"{icon} **{var}**: {corr_val:.3f} ({strength} {direction})")
                
                # Interpretación automática
                st.markdown("**💡 Interpretación:**")
                if len(corr_with_target) > 0:
                    strongest_corr = corr_with_target.iloc[0]
                    strongest_var = corr_with_target.index[0]
                    
                    if abs(strongest_corr) > 0.7:
                        st.success(f"**{strongest_var}** tiene una correlación muy fuerte con **{target_col}** ({strongest_corr:.3f})")
                    elif abs(strongest_corr) > 0.5:
                        st.info(f"**{strongest_var}** tiene una correlación moderada-fuerte con **{target_col}** ({strongest_corr:.3f})")
                    elif abs(strongest_corr) > 0.3:
                        st.warning(f"**{strongest_var}** tiene una correlación moderada con **{target_col}** ({strongest_corr:.3f})")
                    else:
                        st.info(f"Las correlaciones con **{target_col}** son débiles. Esto puede indicar relaciones no lineales o que el target es independiente.")
                
                # Recomendaciones
                high_corr_vars = corr_with_target[abs(corr_with_target) > 0.5]
                if len(high_corr_vars) > 0:
                    st.markdown("**🚀 Recomendaciones:**")
                    st.write(f"• Variables más predictivas para **{target_col}**: {', '.join(high_corr_vars.index[:3])}")
                    st.write(f"• Considera usar estas variables en modelos de predicción")
                    if any(corr_with_target > 0.9):
                        st.write("⚠️ Cuidado con multicolinealidad (correlación >0.9)")
            
            st.markdown("**💡 Código para análisis de correlaciones enfocado:**")
            st.code(f"""
# Análisis de correlación enfocado en variable objetivo
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Seleccionar variable objetivo
target_col = '{target_col}'

# Calcular correlaciones con la variable objetivo
corr_with_target = df.select_dtypes(include=[np.number]).corr()[target_col].drop(target_col)
corr_with_target = corr_with_target.sort_values(key=abs, ascending=False)

print("Correlaciones con", target_col)
print(corr_with_target)

# Visualización de correlaciones con el target
plt.figure(figsize=(10, 6))
corr_with_target.plot(kind='barh', color=['red' if x < 0 else 'blue' for x in corr_with_target])
plt.title(f'Correlaciones con {{target_col}}')
plt.xlabel('Correlación')
plt.axvline(x=0, color='black', linestyle='-', alpha=0.3)
plt.show()

# Identificar variables más predictivas
high_corr_vars = corr_with_target[abs(corr_with_target) > 0.5]
print(f"Variables más correlacionadas con {{target_col}}:")
for var, corr in high_corr_vars.items():
    print(f"  {{var}}: {{corr:.3f}}")

# Matriz completa (opcional)
corr_matrix = df.select_dtypes(include=[np.number]).corr()
plt.figure(figsize=(12, 10))
sns.heatmap(corr_matrix, annot=True, cmap='RdBu_r', center=0)
plt.title('Matriz de Correlaciones Completa')
plt.show()
            """, language='python')
    
    def render_step6_categorical(self):
        """Paso 6: Análisis de Variables Categóricas"""
        st.subheader("📊 Paso 6: Análisis de Variables Categóricas")
        
        if len(self.categorical_cols) > 0:
            selected_cat_col = st.selectbox("📋 Selecciona una columna categórica:", self.categorical_cols)
            
            if selected_cat_col:
                col1, col2 = st.columns(2)
                
                with col1:
                    # Frecuencias
                    value_counts = self.df[selected_cat_col].value_counts()
                    st.markdown(f"**📈 Distribución de {selected_cat_col}:**")
                    
                    # Crear DataFrame con frecuencias y porcentajes
                    freq_df = pd.DataFrame({
                        'Frecuencia': value_counts.values,
                        'Porcentaje': (value_counts.values / len(self.df) * 100).round(2)
                    }, index=value_counts.index)
                    
                    st.dataframe(freq_df)
                    
                    # Gráfico de barras
                    fig = px.bar(x=value_counts.index, y=value_counts.values,
                               title=f'Distribución de {selected_cat_col}',
                               labels={'x': selected_cat_col, 'y': 'Frecuencia'})
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    st.markdown("**💡 Código para análisis categórico:**")
                    st.code(f"""
# Análisis de frecuencias
value_counts = df['{selected_cat_col}'].value_counts()
percentages = df['{selected_cat_col}'].value_counts(normalize=True) * 100

# Información de diversidad
unique_values = df['{selected_cat_col}'].nunique()
most_common = df['{selected_cat_col}'].mode()[0]

print(f"Valores únicos: {{unique_values}}")
print(f"Valor más común: {{most_common}}")

# Visualización
import plotly.express as px
fig = px.bar(x=value_counts.index, y=value_counts.values)
fig.show()
                    """, language='python')
                    
                    # Información adicional
                    unique_count = self.df[selected_cat_col].nunique()
                    most_common = self.df[selected_cat_col].mode()[0] if len(self.df[selected_cat_col].mode()) > 0 else "N/A"
                    
                    st.info(f"""
                    **Información adicional:**
                    - Valores únicos: {unique_count}
                    - Valor más común: {most_common}
                    - Diversidad: {"Alta" if unique_count > len(self.df)*0.1 else "Baja"}
                    """)
    
    def render_step7_insights(self):
        """Paso 7: Insights Automáticos Avanzados"""
        st.subheader("💡 Paso 7: Insights Automáticos Avanzados")
        
        insights = self._generate_automatic_insights()
        
        for i, insight in enumerate(insights, 1):
            st.info(f"**Insight {i}:** {insight}")
    
    def _generate_automatic_insights(self) -> List[str]:
        """Generar insights automáticos del dataset"""
        insights = []
        
        # Insight 1: Columna con más valores únicos
        if len(self.categorical_cols) > 0:
            unique_counts = {col: self.df[col].nunique() for col in self.categorical_cols}
            max_unique_col = max(unique_counts, key=unique_counts.get)
            insights.append(f"📊 **Diversidad categórica:** '{max_unique_col}' tiene {unique_counts[max_unique_col]} valores únicos ({unique_counts[max_unique_col]/len(self.df)*100:.1f}% del dataset)")
        
        # Insight 2: Columna numérica con mayor variabilidad
        if len(self.numeric_cols) > 0:
            cv_values = {col: self.df[col].std() / self.df[col].mean() if self.df[col].mean() != 0 else 0 for col in self.numeric_cols}
            max_cv_col = max(cv_values, key=cv_values.get)
            insights.append(f"📈 **Variabilidad:** '{max_cv_col}' tiene el coeficiente de variación más alto ({cv_values[max_cv_col]:.2f})")
        
        # Insight 3: Análisis de completitud
        completeness = (1 - self.df.isnull().sum() / len(self.df)) * 100
        if len(completeness) > 0:
            least_complete = completeness.idxmin()
            most_complete = completeness.idxmax()
            insights.append(f"🔍 **Completitud:** '{most_complete}' está {completeness[most_complete]:.1f}% completa, '{least_complete}' solo {completeness[least_complete]:.1f}%")
        
        # Insight 4: Distribución de datos
        if len(self.numeric_cols) > 0:
            skewed_cols = []
            for col in self.numeric_cols:
                skewness = scipy_stats.skew(self.df[col].dropna())
                if abs(skewness) > 1:
                    skewed_cols.append((col, skewness))
            
            if skewed_cols:
                most_skewed = max(skewed_cols, key=lambda x: abs(x[1]))
                direction = "positiva" if most_skewed[1] > 0 else "negativa"
                insights.append(f"📊 **Asimetría:** '{most_skewed[0]}' tiene distribución muy sesgada {direction} (skew={most_skewed[1]:.2f})")
        
        return insights
    
    def render_step8_quiz(self):
        """Paso 8: Quiz Interactivo de EDA"""
        st.subheader("🎮 Paso 8: Quiz Interactivo de EDA")
        
        st.markdown("""
        **¡Pon a prueba tus conocimientos!** Selecciona una pregunta y responde basándote en el análisis que acabas de realizar.
        """)
        
        # Generar preguntas dinámicas
        quiz_questions = self._generate_quiz_questions()
        
        if quiz_questions:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                self._render_quiz_interface(quiz_questions)
            
            with col2:
                self._render_quiz_stats()
    
    def _generate_quiz_questions(self) -> List[Dict[str, Any]]:
        """Generar preguntas dinámicas del quiz"""
        questions = []
        
        # Preguntas básicas del dataset
        questions.extend([
            {
                'question': "PASO 1 - ¿Cuántas filas tiene el dataset?",
                'answer': len(self.df),
                'tolerance': 0,
                'hint': "Usa len(df) o df.shape[0]",
                'type': 'integer',
                'step': '📊 Paso 1: Conociendo tus Datos'
            },
            {
                'question': "PASO 1 - ¿Cuántas columnas tiene el dataset?",
                'answer': len(self.df.columns),
                'tolerance': 0,
                'hint': "Usa len(df.columns) o df.shape[1]",
                'type': 'integer',
                'step': '📊 Paso 1: Conociendo tus Datos'
            }
        ])
        
        # Preguntas sobre calidad de datos
        missing_total = self.df.isnull().sum().sum()
        duplicates_count = self.df.duplicated().sum()
        
        questions.extend([
            {
                'question': "PASO 2 - ¿Cuántos valores faltantes hay en total en el dataset?",
                'answer': missing_total,
                'tolerance': 0,
                'hint': "Usa df.isnull().sum().sum()",
                'type': 'integer',
                'step': '🔍 Paso 2: Calidad de Datos'
            },
            {
                'question': "PASO 2 - ¿Cuántas filas duplicadas tiene el dataset?",
                'answer': duplicates_count,
                'tolerance': 0,
                'hint': "Usa df.duplicated().sum()",
                'type': 'integer',
                'step': '🔍 Paso 2: Calidad de Datos'
            }
        ])
        
        # Preguntas sobre distribuciones (si hay columnas numéricas)
        if len(self.numeric_cols) > 0:
            first_numeric = self.numeric_cols[0]
            questions.extend([
                {
                    'question': f"PASO 3 - ¿Cuál es la media de '{first_numeric}'? (redondeado a 2 decimales)",
                    'answer': round(self.df[first_numeric].mean(), 2),
                    'tolerance': 0.05,
                    'hint': f"Usa df['{first_numeric}'].mean()",
                    'type': 'numeric',
                    'step': '📈 Paso 3: Distribuciones'
                },
                {
                    'question': f"PASO 3 - ¿Cuántos valores únicos tiene '{first_numeric}'?",
                    'answer': self.df[first_numeric].nunique(),
                    'tolerance': 0,
                    'hint': f"Usa df['{first_numeric}'].nunique()",
                    'type': 'integer',
                    'step': '📈 Paso 3: Distribuciones'
                }
            ])
        
        return questions
    
    def _render_quiz_interface(self, quiz_questions: List[Dict[str, Any]]):
        """Renderizar interfaz del quiz"""
        # Seleccionar pregunta
        question_options = [q['question'] for q in quiz_questions]
        selected_question = st.selectbox(
            "🤔 Selecciona una pregunta:",
            options=range(len(question_options)),
            format_func=lambda x: question_options[x],
            key="quiz_question"
        )
        
        # Mostrar pregunta seleccionada
        current_q = quiz_questions[selected_question]
        st.markdown(f"**Pregunta:** {current_q['question']}")
        
        # Input para respuesta
        if current_q['type'] == 'integer':
            user_answer = st.number_input(
                "Tu respuesta:", 
                value=0, 
                step=1,
                format="%d",
                key=f"answer_{selected_question}"
            )
        else:  # numeric
            user_answer = st.number_input(
                "Tu respuesta:", 
                value=0.0, 
                step=0.01,
                format="%.2f",
                key=f"answer_{selected_question}"
            )
        
        # Botón para verificar
        if st.button("✅ Verificar Respuesta", key=f"verify_{selected_question}"):
            self._process_quiz_answer(current_q, user_answer)
    
    def _process_quiz_answer(self, question: Dict[str, Any], user_answer: float):
        """Procesar respuesta del quiz"""
        correct_answer = question['answer']
        tolerance = question['tolerance']
        
        is_correct = abs(user_answer - correct_answer) <= tolerance
        
        # Actualizar estadísticas
        st.session_state.quiz_stats['total'] += 1
        if is_correct:
            st.session_state.quiz_stats['correct'] += 1
        
        if is_correct:
            if question['type'] == 'integer':
                st.success(f"🎉 ¡Correcto! La respuesta es {int(correct_answer)}")
            else:
                st.success(f"🎉 ¡Correcto! La respuesta es {correct_answer:.2f}")
            st.balloons()
        else:
            if question['type'] == 'integer':
                st.error(f"❌ Incorrecto. La respuesta correcta es: {int(correct_answer)}")
            else:
                st.error(f"❌ Incorrecto. La respuesta correcta es: {correct_answer:.2f}")
            st.info(f"💡 **Pista:** {question['hint']}")
        
        st.rerun()
    
    def _render_quiz_stats(self):
        """Renderizar estadísticas del quiz"""
        st.markdown("**📊 Estadísticas del Quiz:**")
        
        if st.session_state.quiz_stats['total'] > 0:
            accuracy = (st.session_state.quiz_stats['correct'] / st.session_state.quiz_stats['total']) * 100
            st.metric("🎯 Precisión", f"{accuracy:.1f}%")
            st.metric("✅ Correctas", st.session_state.quiz_stats['correct'])
            st.metric("📝 Total", st.session_state.quiz_stats['total'])
        else:
            st.info("¡Responde algunas preguntas para ver tus estadísticas!")
        
        # Botón para reiniciar estadísticas
        if st.button("🔄 Reiniciar Estadísticas"):
            st.session_state.quiz_stats = {'correct': 0, 'total': 0}
            st.rerun()
    
    def render_step9_recommendations(self):
        """Paso 9: Próximos Pasos Recomendados"""
        st.subheader("🎯 Paso 9: Próximos Pasos Recomendados")
        
        recommendations = self._generate_recommendations()
        
        for i, rec in enumerate(recommendations, 1):
            st.markdown(f"{i}. {rec}")
        
        st.markdown("**💡 Código para implementar recomendaciones:**")
        st.code("""
# Estrategias de limpieza
# 1. Eliminar filas con muchos faltantes
threshold = 0.5  # 50% de datos faltantes
df_clean = df.dropna(thresh=len(df.columns)*threshold)

# 2. Imputar valores faltantes
from sklearn.impute import SimpleImputer
imputer = SimpleImputer(strategy='mean')  # o 'median', 'most_frequent'
df_numeric_imputed = imputer.fit_transform(df.select_dtypes(include=[np.number]))

# 3. Análisis bivariado
import seaborn as sns
sns.pairplot(df.select_dtypes(include=[np.number]))

# 4. Análisis por grupos
for cat_col in df.select_dtypes(include=['object']).columns:
    for num_col in df.select_dtypes(include=[np.number]).columns:
        df.groupby(cat_col)[num_col].describe()
        """, language='python')
    
    def _generate_recommendations(self) -> List[str]:
        """Generar recomendaciones personalizadas"""
        recommendations = []
        
        missing_data = self.df.isnull().sum()
        duplicates = self.df.duplicated().sum()
        
        if missing_data.sum() > 0:
            recommendations.append("🔧 **Limpieza de datos:** Decidir estrategia para valores faltantes (eliminar, imputar, etc.)")
        
        if duplicates > 0:
            recommendations.append("🔧 **Eliminación de duplicados:** Revisar y eliminar filas duplicadas")
        
        if len(self.numeric_cols) >= 2:
            recommendations.append("📊 **Análisis bivariado:** Explorar relaciones entre variables numéricas")
        
        if len(self.categorical_cols) > 0 and len(self.numeric_cols) > 0:
            recommendations.append("📈 **Análisis por grupos:** Comparar variables numéricas según categorías")
        
        recommendations.append("🤖 **Modelado:** Considerar qué variable podría ser objetivo para ML")
        recommendations.append("📋 **Visualizaciones:** Crear dashboards interactivos en la pestaña 'Visualizador D&D'")
        
        return recommendations
    
    def render(self):
        """Método principal para renderizar la pestaña Explorador Guiado"""
        st.header("🔍 Explorador Guiado de Datos")
        
        st.markdown("""
        **Aprende Python mientras exploras tus datos paso a paso.** 
        Este explorador te guía por un análisis EDA completo siguiendo las mejores prácticas.
        """)
        
        # Verificar que hay datos para analizar
        if len(self.df.columns) == 0:
            st.warning("⚠️ No hay columnas para analizar en este dataset.")
            return
        
        # Crear sistema de tabs con nombres cortos para que quepan en una fila
        steps = [
            "📊 Datos",
            "🔍 Calidad", 
            "📈 Distribuciones",
            "🎯 Outliers",
            "🔗 Correlaciones",
            "📊 Categóricas",
            "💡 Insights",
            "🧠 Quiz",
            "🚀 Recomendaciones"
        ]
        
        # Crear tabs para cada paso
        tabs = st.tabs(steps)
        
        with tabs[0]:
            self.render_step1_data_overview()
            
        with tabs[1]:
            self.render_step2_data_quality()
            
        with tabs[2]:
            self.render_step3_distributions()
            
        with tabs[3]:
            self.render_step4_outliers()
            
        with tabs[4]:
            self.render_step5_correlations()
            
        with tabs[5]:
            self.render_step6_categorical()
            
        with tabs[6]:
            self.render_step7_insights()
            
        with tabs[7]:
            self.render_step8_quiz()
            
        with tabs[8]:
            self.render_step9_recommendations()

# Función principal para usar desde la aplicación principal
def render_guided_explorer_tab(df: pd.DataFrame):
    """Función principal para renderizar la pestaña Explorador Guiado"""
    if df is None or df.empty:
        st.error("❌ No hay datos cargados para el Explorador Guiado")
        return
    
    # Crear instancia del Explorador Guiado
    explorer = GuidedExplorer(df)
    
    # Renderizar la pestaña
    explorer.render()