# 🚀 Comandos para Ejecutar el Proyecto Dijkstra Web

## ⚡ Comandos Rápidos de Inicio

### Windows (PowerShell)
```powershell
# 1. Navegar al directorio del proyecto
cd "c:\Users\Asus\OneDrive - XRaptor\Desktop\Trabajo-JMV\Desarrollos-VSCODE\djstra-web"

# 2. Activar entorno virtual
.venv\Scripts\activate

# 3. Ejecutar el servidor
python manage.py runserver

# El servidor estará disponible en: http://127.0.0.1:8000/
```

### Linux/Mac (Bash)
```bash
# 1. Navegar al directorio del proyecto
cd /ruta/a/djstra-web

# 2. Activar entorno virtual
source .venv/bin/activate

# 3. Ejecutar el servidor
python manage.py runserver

# El servidor estará disponible en: http://127.0.0.1:8000/
```

## 🔧 Comandos de Desarrollo

### Gestión de Base de Datos
```bash
# Crear y aplicar migraciones
python manage.py makemigrations
python manage.py migrate

# Crear superusuario (admin)
python manage.py createsuperuser

# Abrir shell de Django
python manage.py shell
```

### Verificación del Sistema
```bash
# Verificar configuración
python manage.py check

# Verificar para producción
python manage.py check --deploy

# Recopilar archivos estáticos (si se usa)
python manage.py collectstatic
```

### Gestión del Entorno Virtual
```bash
# Crear entorno virtual (primera vez)
python -m venv .venv

# Activar entorno virtual
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Desactivar entorno virtual
deactivate

# Instalar dependencias
pip install -r requirements.txt

# Actualizar requirements.txt
pip freeze > requirements.txt
```

## 🌐 URLs Principales

- **Página Principal**: http://127.0.0.1:8000/
- **Crear Grafo**: http://127.0.0.1:8000/graph/create/
- **Gestionar Nodos**: http://127.0.0.1:8000/nodes/manage/
- **Gestionar Arcos**: http://127.0.0.1:8000/edges/manage/
- **Ver Grafo**: http://127.0.0.1:8000/graph/view/
- **Calcular Ruta**: http://127.0.0.1:8000/shortest-path/
- **Admin Django** (si se crea superusuario): http://127.0.0.1:8000/admin/

## 🐛 Solución de Problemas Comunes

### Error: No se encuentra Python
```bash
# Verificar instalación de Python
python --version
# o
python3 --version
```

### Error: No se encuentra el entorno virtual
```bash
# Crear de nuevo el entorno virtual
python -m venv .venv

# Activar e instalar dependencias
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### Error: Puerto 8000 en uso
```bash
# Usar puerto diferente
python manage.py runserver 8080

# O encontrar y matar proceso en puerto 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID_NUMBER> /F

# Linux/Mac:
lsof -ti:8000 | xargs kill -9
```

### Error: Migraciones pendientes
```bash
# Aplicar migraciones
python manage.py migrate

# Si hay conflictos, hacer reset (¡CUIDADO: borra datos!)
python manage.py migrate --run-syncdb
```

## 🔍 Testing

### Pruebas Manuales
1. ✅ Crear un grafo nuevo
2. ✅ Añadir nodos (mínimo 3)
3. ✅ Crear arcos entre nodos
4. ✅ Cambiar nodo origen
5. ✅ Calcular ruta más corta
6. ✅ Visualizar el grafo
7. ✅ Editar pesos de arcos
8. ✅ Cambiar dirección de arcos
9. ✅ Eliminar nodos/arcos

### Ejecutar Tests Automatizados (si existen)
```bash
# Ejecutar todos los tests
python manage.py test

# Ejecutar tests de una app específica
python manage.py test core

# Ejecutar con más detalles
python manage.py test --verbosity=2
```

## 📱 Funcionalidades Implementadas

### ✅ COMPLETADAS:
- [x] 🔵 **Gestión de Nodos**: Crear, editar, eliminar con validación de origen
- [x] ↔️ **Gestión de Arcos**: Crear, editar pesos, cambiar dirección
- [x] 📊 **Múltiples Grafos**: Crear, activar, eliminar grafos
- [x] 🎯 **Algoritmo Dijkstra**: Cálculo de rutas más cortas
- [x] 🖼️ **Visualización SVG**: Representación gráfica interactiva
- [x] 🎨 **Interfaz Moderna**: Templates HTML con Bootstrap styling
- [x] 🗃️ **Base de Datos**: Modelos Django con relaciones
- [x] 🔄 **Migraciones**: Sistema de base de datos completamente configurado

### 🎯 CARACTERÍSTICAS AVANZADAS:
- [x] **Cambio dinámico de nodo origen**
- [x] **Validación inteligente al eliminar nodos origen**
- [x] **Arcos dirigidos y bidireccionales**
- [x] **Cambio de dirección de arcos en tiempo real**
- [x] **Visualización de rutas óptimas en el grafo**
- [x] **Información detallada de distancias**

## 🎉 ¡El proyecto está listo para usar!

🌟 **Estado**: ✅ COMPLETAMENTE FUNCIONAL
🌟 **Servidor**: ✅ EJECUTÁNDOSE EN http://127.0.0.1:8000/
🌟 **Base de Datos**: ✅ CONFIGURADA Y MIGRADA
🌟 **Entorno**: ✅ VIRTUAL ENVIRONMENT ACTIVO

### 🚀 Para empezar ahora mismo:
```bash
.venv\Scripts\activate
python manage.py runserver
```

Luego abre tu navegador en: **http://127.0.0.1:8000/**