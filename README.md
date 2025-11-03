# 🎯 Dijkstra Web - Aplicación de Grafos Inteligente

Una aplicación web avanzada para crear, gestionar y analizar grafos usando el algoritmo de Dijkstra. Perfecta para educación, investigación y aplicaciones prácticas de teoría de grafos.

![Python](https://img.shields.io/badge/python-v3.12+-blue.svg)
![Django](https://img.shields.io/badge/django-v5.1.4-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## ✨ Características Principales

### 🔵 Gestión Avanzada de Nodos
- ➕ **Crear nodos** con posicionamiento personalizable (coordenadas X, Y)
- ✏️ **Editar nodos** existentes: nombre, posición y estado de origen
- 🎯 **Cambiar nodo origen** dinámicamente
- 🗑️ **Eliminar nodos** inteligentemente (con validación de nodo origen)
- 📊 **Visualización** de conexiones y estadísticas por nodo

### ↔️ Gestión Completa de Arcos
- ➕ **Crear arcos** dirigidos o bidireccionales
- ✏️ **Modificar pesos** de arcos existentes
- 🔄 **Cambiar dirección** (dirigido ↔ bidireccional) en tiempo real
- 🗑️ **Eliminar arcos** con confirmación
- 📈 **Visualización** clara de conexiones y tipos

### 📊 Múltiples Grafos
- 🏗️ **Crear múltiples grafos** en la misma aplicación
- 🔄 **Activar/cambiar** entre diferentes grafos
- 🗂️ **Gestionar** nombres y descripciones de grafos
- 🗑️ **Eliminar grafos** completos con validación

### 🎯 Algoritmo de Dijkstra Avanzado
- 🧭 **Cálculo automático** de rutas más cortas
- 📏 **Mostrar distancias** a todos los nodos desde el origen
- 🛤️ **Visualización paso a paso** del camino óptimo
- 📈 **Representación gráfica** de la ruta en el SVG
- ⚡ **Resultados en tiempo real** con explicaciones detalladas

### 🎨 Interfaz de Usuario Moderna
- 🖼️ **Visualización SVG** interactiva y clara
- 📱 **Diseño responsive** para todos los dispositivos
- 🎨 **Colores intuitivos** (origen, destino, ruta óptima)
- 📋 **Navegación fluida** entre secciones
- 💡 **Ayuda contextual** y explicaciones del algoritmo

## Tecnologías Utilizadas

- **Backend**: Django 5.1.4
- **Base de datos**: SQLite
- **Frontend**: HTML, CSS, JavaScript
- **Visualización**: SVG nativo

## 🚀 Instalación Rápida

### Requisitos Previos
- Python 3.12 o superior
- Git (opcional, para clonar el repositorio)

### Pasos de Instalación

1. **Clonar el repositorio** (o descargar ZIP)
   ```bash
   git clone https://github.com/tu-usuario/djstra-web.git
   cd djstra-web
   ```

2. **Crear entorno virtual**
   ```bash
   # Windows
   python -m venv .venv
   .venv\Scripts\activate
   
   # Linux/Mac
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar base de datos**
   ```bash
   python manage.py migrate
   ```

5. **Ejecutar servidor de desarrollo**
   ```bash
   python manage.py runserver
   ```

6. **¡Listo!** 🎉 Navega a: `http://127.0.0.1:8000/`

## 📖 Guía de Uso

### 1. 🏠 Página Principal
- Ver resumen de grafos disponibles
- Acceder a gestión de nodos y arcos
- Crear nuevos grafos o activar existentes

### 2. 🔵 Gestión de Nodos
- **Crear nodo**: Define nombre y posición
- **Editar nodo**: Modifica propiedades o cambia origen
- **Eliminar nodo**: Sistema inteligente de validación de origen

### 3. ↔️ Gestión de Arcos
- **Crear arco**: Conecta nodos con peso personalizado
- **Modificar arco**: Cambia peso o dirección
- **Tipos**: Dirigidos (→) o bidireccionales (↔)

### 4. 🎯 Calcular Rutas
- Selecciona nodo destino (origen ya definido)
- Obtén la ruta más corta con distancia total
- Visualiza el camino paso a paso
- Ve todas las distancias desde el origen

### 5. 📊 Visualización del Grafo
- **Nodos rojos**: Origen del grafo
- **Nodos azules**: Nodos normales
- **Nodos naranjas**: Nodos en la ruta óptima
- **Líneas gruesas rojas**: Ruta más corta calculada

## 🏗️ Arquitectura del Proyecto

```
djstra-web/
├── config/              # Configuración Django
├── core/                # Aplicación principal
│   ├── models.py       # Modelos: Graph, Node, Edge
│   ├── views.py        # Vistas para CRUD y algoritmos
│   ├── forms.py        # Formularios Django
│   ├── algorithms.py   # Implementación de Dijkstra
│   └── urls.py         # Rutas de la aplicación
├── templates/           # Plantillas HTML
├── requirements.txt     # Dependencias Python
└── manage.py           # Comando Django
```

## 🧮 Algoritmo de Dijkstra

### ¿Cómo Funciona?
1. **Inicialización**: Distancia 0 al origen, ∞ a los demás
2. **Selección**: Elige nodo no visitado con menor distancia
3. **Relajación**: Actualiza distancias de nodos vecinos
4. **Repetición**: Continúa hasta visitar todos los nodos
5. **Resultado**: Distancia mínima garantizada a todos los nodos

### Características de la Implementación
- ✅ **Soporte para arcos dirigidos y bidireccionales**
- ✅ **Manejo de grafos desconectados**
- ✅ **Optimización para múltiples consultas**
- ✅ **Validación de pesos positivos**

## 🎓 Casos de Uso Educativos

- **Enseñanza de Algoritmos**: Visualización paso a paso
- **Teoría de Grafos**: Ejemplos prácticos y interactivos  
- **Optimización**: Problemas de rutas más cortas
- **Investigación**: Análisis de redes y grafos complejos

## 🤝 Contribuciones

¡Las contribuciones son bienvenidas! Para contribuir:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 👨‍💻 Autor

**JMV Development Team**
- 📧 Email: [tu-email@ejemplo.com]
- 🐙 GitHub: [tu-usuario]

## 🙏 Agradecimientos

- Algoritmo de Dijkstra por Edsger W. Dijkstra (1956)
- Django Framework por Django Software Foundation
- Comunidad Python por herramientas y librerías

---

⭐ **¡Si te gusta este proyecto, no olvides darle una estrella!** ⭐

Desarrollado como parte del aprendizaje de algoritmos de grafos y Django.