# 🤝 Guía de Contribución - PandasAI Academy

¡Gracias por tu interés en contribuir a **PandasAI Academy**! Esta guía te ayudará a empezar de manera efectiva.

## 🎯 Formas de Contribuir

### 🐛 **Reportar Bugs**
- Usa las [GitHub Issues](https://github.com/tu-usuario/pandasai-academy/issues)
- Incluye información detallada sobre el error
- Proporciona pasos para reproducir el problema
- Adjunta capturas de pantalla si es relevante

### 💡 **Sugerir Nuevas Características**
- Abre un issue con la etiqueta `enhancement`
- Describe claramente la funcionalidad propuesta
- Explica por qué sería útil para los usuarios
- Considera la arquitectura modular existente

### 📝 **Mejorar Documentación**
- Correcciones en README.md
- Mejoras en comentarios del código
- Ejemplos adicionales de uso
- Traducción a otros idiomas

### 🏗️ **Contribuir Código**
- Nuevos módulos educativos
- Mejoras en la arquitectura
- Optimizaciones de rendimiento
- Corrección de bugs

## 🚀 Proceso de Contribución

### 1️⃣ **Preparación**

```bash
# Fork el repositorio en GitHub
# Clona tu fork
git clone https://github.com/TU-USUARIO/pandasai-academy.git
cd pandasai-academy

# Configura el upstream
git remote add upstream https://github.com/USUARIO-ORIGINAL/pandasai-academy.git

# Crea entorno virtual
conda create -n pandasai-dev python=3.11
conda activate pandasai-dev

# Instala dependencias de desarrollo
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Si existe
```

### 2️⃣ **Desarrollo**

```bash
# Crea una rama para tu feature
git checkout -b feature/mi-nueva-funcionalidad

# O para bug fixes
git checkout -b fix/descripcion-del-bug
```

### 3️⃣ **Escribir Código**

#### 📐 **Estándares de Código**
- **PEP 8**: Seguir las convenciones de Python
- **Docstrings**: Documentar todas las funciones y clases
- **Type Hints**: Usar anotaciones de tipo cuando sea posible
- **Arquitectura Modular**: Mantener la separación de responsabilidades

#### 🏗️ **Estructura de Módulos**
```python
"""
Módulo: Descripción breve
Funcionalidades principales
"""

import streamlit as st
import pandas as pd
from typing import Optional, Dict, Any

class MiNuevoModulo:
    """Clase principal para el nuevo módulo"""
    
    def __init__(self, df: pd.DataFrame):
        """
        Inicializar módulo
        
        Args:
            df: DataFrame de pandas con los datos
        """
        self.df = df
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Inicializar variables de session state"""
        if 'mi_modulo_state' not in st.session_state:
            st.session_state.mi_modulo_state = {}
    
    def render(self):
        """Método principal para renderizar el módulo"""
        st.header("Mi Nuevo Módulo")
        
        # Validación de datos
        if self.df is None or self.df.empty:
            st.warning("No hay datos disponibles")
            return
        
        # Lógica principal
        self._render_main_content()
    
    def _render_main_content(self):
        """Renderizar contenido principal (método privado)"""
        # Tu implementación aquí
        pass

def render_mi_modulo_tab(df: pd.DataFrame):
    """
    Función principal para usar desde la aplicación
    
    Args:
        df: DataFrame con los datos a analizar
    """
    if df is None or df.empty:
        st.error("❌ No hay datos cargados")
        return
    
    modulo = MiNuevoModulo(df)
    modulo.render()
```

#### 🧪 **Testing**
```python
# tests/test_mi_modulo.py
import pytest
import pandas as pd
from components.mi_modulo import MiNuevoModulo

def test_mi_modulo_initialization():
    df = pd.DataFrame({'test': [1, 2, 3]})
    modulo = MiNuevoModulo(df)
    assert modulo.df is not None
    assert len(modulo.df) == 3

def test_mi_modulo_empty_data():
    df = pd.DataFrame()
    modulo = MiNuevoModulo(df)
    # Verificar comportamiento con datos vacíos
```

### 4️⃣ **Validación**

```bash
# Ejecutar tests
python -m pytest tests/

# Verificar estilo de código
flake8 components/
black components/  # Formatear código

# Verificar tipos
mypy components/

# Probar la aplicación
streamlit run PandasAI_Academy.py
```

### 5️⃣ **Commit y Push**

```bash
# Commits descriptivos
git add .
git commit -m "feat: agregar módulo de análisis de sentimientos

- Implementa análisis de texto con VADER
- Añade visualizaciones de polaridad
- Incluye ejemplos interactivos
- Actualiza documentación del módulo"

# Push a tu fork
git push origin feature/mi-nueva-funcionalidad
```

### 6️⃣ **Pull Request**

1. **Crear PR**: Desde GitHub, crea un Pull Request
2. **Título descriptivo**: `feat: Módulo de Análisis de Sentimientos`
3. **Descripción completa**:

```markdown
## 📋 Descripción
Breve descripción de los cambios realizados.

## 🎯 Tipo de Cambio
- [ ] Bug fix (cambio que corrige un problema)
- [x] Nueva característica (cambio que añade funcionalidad)
- [ ] Cambio que rompe compatibilidad
- [ ] Mejora de documentación

## 🧪 Testing
- [x] Añadí tests que prueban mi cambio
- [x] Todos los tests existentes pasan
- [x] Probé manualmente la funcionalidad

## 📸 Capturas de Pantalla
(Si aplica, añade capturas de la nueva funcionalidad)

## 📝 Checklist
- [x] Mi código sigue el estilo del proyecto
- [x] Realicé self-review del código
- [x] Añadí comentarios en áreas complejas
- [x] Actualicé la documentación relevante
```

## 📐 Estándares de Calidad

### ✅ **Requisitos Mínimos**
- **Funcionalidad**: El código debe funcionar correctamente
- **Tests**: Inclir tests para nueva funcionalidad
- **Documentación**: Documentar código y cambios
- **Compatibilidad**: No romper funcionalidad existente

### 🎨 **Mejores Prácticas**
- **Manejo de Errores**: Try-catch apropiados con mensajes claros
- **Session State**: Usar correctamente el estado de Streamlit
- **Performance**: Optimizar para datasets grandes
- **UX**: Interfaz intuitiva y responsive

### 🚫 **Qué Evitar**
- **Hardcoding**: No valores fijos en el código
- **Imports Globales**: Solo importar lo necesario
- **State Pollution**: No contaminar el session state global
- **Breaking Changes**: No romper la API existente

## 🏷️ **Etiquetas de Issues y PRs**

### 🐛 **Bug Reports**
- `bug` - Error en el código
- `critical` - Bug crítico que rompe funcionalidad
- `ui` - Problemas de interfaz de usuario

### 💡 **Enhancements**
- `enhancement` - Nueva funcionalidad
- `optimization` - Mejoras de rendimiento
- `documentation` - Mejoras en documentación

### 🏗️ **Desarrollo**
- `architecture` - Cambios en la arquitectura
- `refactor` - Refactorización de código
- `testing` - Relacionado con tests

## 💬 Comunicación

### 📞 **Canales**
- **Issues**: Para bugs y sugerencias
- **Discussions**: Para preguntas generales
- **Email**: Para temas sensibles

### 💡 **Tips para Issues**
- **Títulos claros**: "Error al cargar CSV con caracteres especiales"
- **Contexto**: Versión, SO, pasos para reproducir
- **Ejemplos**: Código o datos que causan el problema

## 🎉 Reconocimiento

Los contribuidores serán reconocidos en:
- **README.md**: Sección de contribuidores
- **CHANGELOG.md**: Historial de cambios
- **Releases**: Notas de versión

## ❓ ¿Preguntas?

Si tienes dudas sobre cómo contribuir:
1. Revisa la [documentación](README.md)
2. Busca en [issues existentes](https://github.com/tu-usuario/pandasai-academy/issues)
3. Abre un [nuevo issue](https://github.com/tu-usuario/pandasai-academy/issues/new) con la etiqueta `question`

---

**¡Gracias por contribuir a PandasAI Academy! 🎓✨**