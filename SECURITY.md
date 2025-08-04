# 🔒 Política de Seguridad - PandasAI Academy

## 📋 Versiones Soportadas

Actualmente proporcionamos actualizaciones de seguridad para las siguientes versiones:

| Versión | Soporte          |
| ------- | ---------------- |
| 2.0.x   | ✅ Sí            |
| 1.5.x   | ✅ Sí            |
| 1.0.x   | ⚠️ Solo críticos |
| < 1.0   | ❌ No            |

## 🚨 Reportar Vulnerabilidades de Seguridad

La seguridad de PandasAI Academy es nuestra prioridad. Si descubres una vulnerabilidad de seguridad, por favor sigue estos pasos:

### 🔒 **Para Vulnerabilidades Críticas**
**NO** abras un issue público. En su lugar:

1. **Envía un email** a: [security@pandasai-academy.com] (reemplaza con tu email)
2. **Incluye** en el asunto: `[SECURITY] Vulnerabilidad en PandasAI Academy`
3. **Proporciona** detalles completos de la vulnerabilidad
4. **Espera** nuestra respuesta dentro de 48 horas

### ⚠️ **Para Vulnerabilidades Menores**
Puedes abrir un issue público con la etiqueta `security`.

## 🛡️ Qué Consideramos Vulnerabilidades

### 🔴 **Críticas**
- Ejecución remota de código (RCE)
- Acceso no autorizado a archivos del sistema
- Exposición de API keys o credenciales
- Inyección de código Python
- Acceso a datos de otros usuarios

### 🟡 **Moderadas**
- Cross-Site Scripting (XSS) en componentes web
- Exposición de información sensible en logs
- Bypassing de validaciones de entrada
- Vulnerabilidades de dependencias conocidas

### 🟢 **Menores**
- Problemas de configuración insegura
- Exposición de información no crítica
- Vulnerabilidades que requieren acceso físico

## 🔒 Mejores Prácticas de Seguridad

### 👤 **Para Usuarios**

#### 🔑 **Manejo de API Keys**
```bash
# ✅ CORRECTO: Usar archivo .env
echo "OPENAI_API_KEY=sk-..." > .env

# ❌ INCORRECTO: Hardcodear en código
OPENAI_API_KEY = "sk-..."  # ¡NUNCA hagas esto!
```

#### 📊 **Datos Sensibles**
- **NO** cargues datasets con información personal identificable (PII)
- **Revisa** tus datos antes de usar funcionalidades de IA
- **Considera** anonimizar datos sensibles antes de cargarlos

#### 🌐 **Conexiones**
- **Usa HTTPS** siempre que sea posible
- **Verifica** que estás usando la versión oficial del proyecto
- **Mantén actualizada** la aplicación a la última versión

### 👨‍💻 **Para Desarrolladores**

#### 🔒 **Código Seguro**
```python
# ✅ CORRECTO: Validar entrada del usuario
def process_user_input(user_input: str) -> str:
    if not isinstance(user_input, str):
        raise ValueError("Input must be string")
    
    # Sanitizar entrada
    sanitized = user_input.strip()[:1000]  # Limitar longitud
    return sanitized

# ❌ INCORRECTO: Ejecutar directamente
def unsafe_function(user_input):
    exec(user_input)  # ¡Muy peligroso!
```

#### 📝 **Manejo de Errores**
```python
# ✅ CORRECTO: No exponer información sensible
try:
    process_data()
except Exception as e:
    logger.error(f"Error processing data: {type(e).__name__}")
    st.error("Error procesando datos. Intenta de nuevo.")

# ❌ INCORRECTO: Exponer detalles internos
except Exception as e:
    st.error(f"Error: {e}")  # Puede exponer rutas, credenciales, etc.
```

#### 🔐 **Session State**
```python
# ✅ CORRECTO: Validar session state
def get_safe_session_value(key: str, default=None):
    if key in st.session_state:
        return st.session_state[key]
    return default

# ❌ INCORRECTO: Acceso directo sin validación
value = st.session_state[key]  # Puede fallar o exponer datos
```

### 🏗️ **Arquitectura Segura**

#### 🔄 **Principio de Menor Privilegio**
- Cada módulo solo tiene acceso a lo que necesita
- Session state compartido mínimo
- Validación en cada capa

#### 🛡️ **Defensa en Profundidad**
- Validación de entrada en UI
- Sanitización en lógica de negocio  
- Validación final antes de procesamiento

#### 📊 **Auditoría**
- Logs de seguridad para acciones críticas
- Monitoreo de patrones anómalos
- Registro de errores sin información sensible

## 🔍 Auditorías de Dependencias

### 📦 **Dependencias Principales**
Monitoreamos regularmente nuestras dependencias principales:

- **Streamlit**: Framework web - actualizaciones regulares
- **PandasAI**: IA para datos - versiones estables únicamente
- **OpenAI**: API de IA - uso a través de librerías oficiales
- **Pandas**: Manipulación de datos - versiones LTS

### 🔄 **Proceso de Actualización**
1. **Revisión semanal** de vulnerabilidades conocidas
2. **Testing automático** con nuevas versiones
3. **Actualización gradual** con testing extensivo
4. **Rollback plan** para cada actualización

## 📊 Reportes de Transparencia

### 📈 **Estadísticas de Seguridad** (Último Trimestre)
- **Vulnerabilidades reportadas**: 0
- **Tiempo promedio de respuesta**: N/A
- **Tiempo promedio de resolución**: N/A
- **Actualizaciones de seguridad**: 2

### 🏆 **Programa de Reconocimiento**
Reconocemos a los investigadores de seguridad que nos ayudan:

- **Hall of Fame** público para reportes válidos
- **Reconocimiento** en release notes
- **Certificado** de agradecimiento (para vulnerabilidades críticas)

## ⚠️ Descargos de Responsabilidad

### 🎯 **Uso Responsable**
- Esta aplicación está diseñada para propósitos educativos
- Los usuarios son responsables de los datos que cargan
- No recomendamos procesar datos altamente sensibles

### 🔒 **Limitaciones**
- La seguridad depende también de la configuración del usuario
- Recomendamos entornos de desarrollo aislados
- Para uso productivo, considera revisiones de seguridad adicionales

## 📞 Contacto de Seguridad

### 📧 **Email Principal**
- **Seguridad**: [security@pandasai-academy.com]
- **Respuesta**: Dentro de 48 horas para críticas

### 🔑 **PGP Key** (Opcional)
```
-----BEGIN PGP PUBLIC KEY BLOCK-----
[Tu clave PGP pública aquí si decides usarla]
-----END PGP PUBLIC KEY BLOCK-----
```

## 📝 Historial de Cambios de Seguridad

### 🔄 **v2.0.0 (2024-07-31)**
- ✅ Arquitectura modular implementada
- ✅ Validación mejorada de entrada de usuario
- ✅ Separación de responsabilidades de seguridad

### 🔄 **v1.5.0 (2024-07-30)**
- ✅ Mejoras en manejo de API keys
- ✅ Validación de tipos de archivo

---

**Última actualización**: 2024-07-31  
**Próxima revisión**: 2024-10-31

**¡La seguridad es responsabilidad de todos! 🛡️**