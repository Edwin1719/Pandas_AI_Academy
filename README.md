# 🎓 PandasAI Academy - Versión Modular

**Plataforma educativa profesional para análisis de datos con inteligencia artificial**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.27.2+-red.svg)](https://streamlit.io)
[![PandasAI](https://img.shields.io/badge/PandasAI-2.2.14+-green.svg)](https://github.com/sinaptik-ai/pandas-ai)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--3.5--turbo-orange.svg)](https://openai.com)
[![Architecture](https://img.shields.io/badge/Architecture-Modular-purple.svg)](#-arquitectura-modular)

---

## 🚀 Descripción

**PandasAI Academy** es una plataforma educativa de **nueva generación** que revoluciona el aprendizaje de análisis de datos. Combina **inteligencia artificial conversacional** con **enseñanza práctica** de Python, pandas y Machine Learning, utilizando una **arquitectura completamente modular** para máximo rendimiento y escalabilidad.

### ✨ Características Principales

#### 🤖 **Módulos Educativos Especializados**
- **Chat IA Global**: Conversa con tus datos usando lenguaje natural
- **Tutor de Pandas**: Aprende múltiples formas de resolver problemas con código real  
- **Explorador Guiado**: Análisis EDA paso a paso con quiz interactivo
- **Visualizador Drag & Drop**: Crea gráficos arrastrando columnas (PyGWalker)
- **ML Educativo**: Entrena modelos automáticamente con PyCaret

#### 🏗️ **Arquitectura Profesional**
- **Modularidad Completa**: Cada funcionalidad en módulos independientes
- **Carga Optimizada**: Lazy loading para máximo rendimiento
- **Escalabilidad**: Fácil extensión y mantenimiento
- **Manejo Robusto**: Error handling inteligente por módulo

#### 🎯 **Características Técnicas Avanzadas**
- **Imports Inteligentes**: Solo carga lo necesario por pestaña
- **Cache Optimizado**: Sistema de cache multinivel
- **Compatibilidad**: Soporte para múltiples versiones de librerías
- **Documentación**: Código auto-documentado y estructurado

---

## 📁 Arquitectura Modular

```
PandasAI_Academy/
│
├── 🏠 PandasAI_Academy.py          # Archivo principal (coordinador)
├── 📚 README.md                    # Documentación completa
├── 📋 requirements.txt             # Dependencias del proyecto
├── 📊 TiendaTecnologiaLatam.csv   # Dataset de ejemplo
│
├── ⚙️ config/                      # Configuración global
│   ├── __init__.py
│   └── settings.py                 # Configuraciones, estilos, constantes
│
├── 🛠️ utils/                       # Utilidades compartidas
│   ├── __init__.py
│   └── helpers.py                  # Funciones auxiliares, cache, métricas
│
└── 🧩 components/                  # Módulos especializados
    ├── __init__.py
    ├── chat_ai.py                  # 🤖 Chat IA conversacional
    ├── pandas_tutor.py             # 👨‍🏫 Tutor interactivo
    ├── guided_explorer.py          # 🔍 Explorador guiado + Quiz
    ├── drag_drop_visualizer.py     # 🎨 Visualizador D&D
    └── ml_educator.py              # 🤖 Machine Learning educativo
```

### 🔄 **Flujo de la Aplicación**

1. **Coordinador Principal** (`PandasAI_Academy.py`): 
   - Inicializa configuración global
   - Gestiona carga de datos
   - Coordina navegación entre pestañas

2. **Módulos Especializados** (`components/`):
   - Cada pestaña es un módulo independiente
   - Carga lazy de dependencias específicas
   - Manejo de errores localizado

3. **Servicios Compartidos** (`config/`, `utils/`):
   - Configuración centralizada
   - Funciones auxiliares reutilizables
   - Sistema de cache inteligente

---

## 🚀 Instalación y Configuración

### 📋 Prerrequisitos

- **Python 3.8+**
- **OpenAI API Key** (para funcionalidades de IA)

### 1️⃣ Clonar el Repositorio

```bash
git clone https://github.com/tu-usuario/pandasai-academy.git
cd pandasai-academy
```

### 2️⃣ Crear Entorno Virtual

```bash
# Con conda (recomendado)
conda create -n pandasai python=3.11
conda activate pandasai

# O con venv
python -m venv pandasai
source pandasai/bin/activate  # Linux/Mac
# pandasai\Scripts\activate   # Windows
```

### 3️⃣ Instalar Dependencias

```bash
# Instalación básica
pip install -r requirements.txt

# Instalación completa (incluye todas las funcionalidades)
pip install streamlit pandas plotly
pip install pandasai openai python-dotenv
pip install pycaret pygwalker  # Para ML y visualizaciones avanzadas
pip install streamlit-aggrid scipy pillow
```

### 4️⃣ Configurar Variables de Entorno

Crea un archivo `.env` en la raíz del proyecto:

```env
OPENAI_API_KEY=tu_api_key_aqui
```

### 5️⃣ Ejecutar la Aplicación

```bash
streamlit run PandasAI_Academy.py
```

---

## 📚 Guía de Uso

### 🏁 **Inicio Rápido**

1. **Carga tu Dataset**: Arrastra un archivo CSV o Excel en la barra lateral
2. **Explora las Pestañas**: Navega por los 5 módulos educativos
3. **Aprende Interactivamente**: Cada módulo incluye código ejecutable y explicaciones

### 🎯 **Módulos Detallados**

#### 🤖 **Chat IA**
- **Propósito**: Análisis conversacional de datos
- **Características**:
  - Preguntas en lenguaje natural
  - Respuestas con código Python generado
  - Visualizaciones automáticas
  - Ejemplos pre-configurados

**Ejemplo de uso:**
```
👤 Usuario: "¿Cuáles son las ventas promedio por categoría?"
🤖 IA: [Genera análisis + código + gráfico]
```

#### 👨‍🏫 **Tutor de Pandas**
- **Propósito**: Aprendizaje interactivo de operaciones pandas
- **Características**:
  - 3 métodos diferentes para cada operación
  - Código adaptado a tus datos reales
  - Explicaciones claras de ventajas/desventajas

**Temas cubiertos:**
- Filtrado de datos
- Agrupaciones y agregaciones
- Ordenamiento
- Limpieza de datos
- Estadísticas descriptivas
- Selección de columnas
- Creación de nuevas variables

#### 🔍 **Explorador Guiado**
- **Propósito**: Análisis exploratorio paso a paso (EDA)
- **Características**:
  - 9 pasos estructurados de EDA
  - Quiz interactivo con verificación automática
  - Insights automáticos del dataset
  - Recomendaciones personalizadas

**Estructura del análisis:**
1. **Conociendo los datos** - Forma, tipos, memoria
2. **Calidad de datos** - Valores faltantes, duplicados
3. **Distribuciones** - Estadísticas, histogramas, box plots
4. **Detección de outliers** - Método IQR automatizado
5. **Correlaciones** - Matriz de correlación, pairs plot
6. **Variables categóricas** - Frecuencias, diversidad
7. **Insights automáticos** - Patrones descubiertos por IA
8. **Quiz interactivo** - Preguntas dinámicas sobre tus datos
9. **Recomendaciones** - Próximos pasos sugeridos

#### 🎨 **Visualizador Drag & Drop**
- **Propósito**: Creación de visualizaciones interactivas
- **Características**:
  - Interfaz tipo Tableau con PyGWalker
  - Drag & drop de columnas
  - Exportación de gráficos
  - Fallback con visualizaciones básicas

#### 🤖 **ML Educativo**
- **Propósito**: Aprendizaje práctico de Machine Learning
- **Características**:
  - Detección automática del tipo de problema
  - Comparación de múltiples algoritmos
  - Modelos pre-entrenados con PyCaret
  - Explicaciones de métricas
  - Feature importance automático
  - Código ML generado

---

## 🛠️ Configuración Avanzada

### ⚙️ **Personalización de Configuración**

Edita `config/settings.py` para personalizar:

```python
# Configuración de página
PAGE_CONFIG = {
    "page_title": "Tu Título Personalizado",
    "page_icon": "🎯",
    "layout": "wide"
}

# Límites personalizados
LIMITS = {
    'max_file_size_mb': 500,
    'max_rows_for_ml': 50000
}
```

### 🎨 **Estilos Personalizados**

Modifica `CUSTOM_CSS` en `config/settings.py` para cambiar la apariencia:

```python
CUSTOM_CSS = """
<style>
    .metric-card {
        background-color: #tu-color;
        /* Tus estilos personalizados */
    }
</style>
"""
```

### 📊 **Agregar Nuevos Módulos**

1. **Crear nuevo módulo** en `components/`:
```python
# components/mi_nuevo_modulo.py
def render_mi_modulo_tab(df):
    st.header("Mi Nuevo Módulo")
    # Tu lógica aquí
```

2. **Importar en el archivo principal**:
```python
from components.mi_nuevo_modulo import render_mi_modulo_tab
```

3. **Agregar a la configuración**:
```python
# config/settings.py
TAB_CONFIG = [..., "Mi Nuevo Módulo"]
```

---

## 🔧 Solución de Problemas

### ❓ **Problemas Comunes**

#### 🚫 Error de API Key
```
❌ Error: No se encontró la API key de OpenAI
```
**Solución**: Verifica que el archivo `.env` exista y contenga `OPENAI_API_KEY=tu_key`

#### 📦 Error de Dependencias
```
❌ Error: ModuleNotFoundError: No module named 'pycaret'
```
**Solución**: Instala la dependencia faltante:
```bash
pip install pycaret>=3.2.0
```

#### 🎨 Error en Visualizador
```
❌ Error: PyGWalker no está instalado
```
**Solución**: 
```bash
pip install pygwalker>=0.4.0
```

#### 💾 Problemas de Memoria
**Síntomas**: Aplicación lenta con datasets grandes
**Solución**: 
- Reduce el tamaño del dataset (< 10k filas recomendado)
- Limpia el cache: Sidebar > Performance > Limpiar Cache

### 🐛 **Reportar Problemas**

1. **Revisa los logs** en la consola de Streamlit
2. **Verifica la configuración** de tu entorno
3. **Crea un issue** con la descripción detallada del problema

---

## 🤝 Contribuciones

### 📝 **Cómo Contribuir**

1. **Fork** el repositorio
2. **Crea una rama** para tu funcionalidad: `git checkout -b feature/nueva-funcionalidad`
3. **Desarrolla** siguiendo la arquitectura modular
4. **Prueba** tu código con diferentes datasets
5. **Documenta** los cambios en el README
6. **Envía un Pull Request**

### 🏗️ **Guías de Desarrollo**

#### **Estructura de Módulos**
```python
# Plantilla para nuevos módulos
class MiModulo:
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.initialize_session_state()
    
    def initialize_session_state(self):
        # Inicializar variables de sesión
        pass
    
    def render(self):
        # Lógica principal del módulo
        st.header("Mi Módulo")
        # Tu código aquí

def render_mi_modulo_tab(df: pd.DataFrame):
    """Función principal para usar desde la aplicación"""
    if df is None or df.empty:
        st.error("❌ No hay datos cargados")
        return
    
    modulo = MiModulo(df)
    modulo.render()
```

#### **Buenas Prácticas**
- ✅ **Manejo de errores** en cada función
- ✅ **Documentación** en docstrings
- ✅ **Validación de datos** antes de procesar
- ✅ **Session state** para persistencia
- ✅ **Cache** para operaciones costosas

---

## 📄 Licencia

Este proyecto está licenciado bajo la **MIT License** - ver el archivo [LICENSE](LICENSE) para detalles.

---

## 👥 Créditos y Reconocimientos

### 🏆 **Tecnologías Principales**
- **[Streamlit](https://streamlit.io/)** - Framework de aplicaciones web
- **[PandasAI](https://github.com/sinaptik-ai/pandas-ai)** - IA para análisis de datos
- **[OpenAI](https://openai.com/)** - Modelos de lenguaje GPT
- **[PyCaret](https://pycaret.org/)** - Machine Learning automatizado  
- **[PyGWalker](https://github.com/Kanaries/pygwalker)** - Visualizaciones drag & drop
- **[Plotly](https://plotly.com/)** - Gráficos interactivos

### 💡 **Inspiración**
Este proyecto nace de la necesidad de **democratizar el análisis de datos** y hacer que el aprendizaje de Python sea **accesible, interactivo y práctico** para todos los niveles.

---

## 📞 Contacto y Soporte

- **📧 Email**: [tu-email@ejemplo.com]
- **🐛 Issues**: [GitHub Issues](https://github.com/tu-usuario/pandasai-academy/issues)
- **💬 Discusiones**: [GitHub Discussions](https://github.com/tu-usuario/pandasai-academy/discussions)

---

<div align="center">

**🎓 PandasAI Academy - Donde la IA se encuentra con la educación en datos**

[![Hecho con ❤️](https://img.shields.io/badge/Hecho%20con-❤️-red.svg)](https://github.com/tu-usuario/pandasai-academy)
[![Python](https://img.shields.io/badge/Powered%20by-Python-blue.svg)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Built%20with-Streamlit-red.svg)](https://streamlit.io)

</div>