# Deployment Guide

## Para producción

### Variables de entorno requeridas

Crear un archivo `.env` con las siguientes variables:

```env
SECRET_KEY=clave_secreta_muy_segura_y_larga
DEBUG=0
ALLOWED_HOSTS=tu-dominio.com,www.tu-dominio.com
```

### Comandos de deployment

```bash
# Instalar dependencias
pip install -r requirements.txt

# Aplicar migraciones
python manage.py migrate

# Recopilar archivos estáticos
python manage.py collectstatic --noinput

# Crear superusuario
python manage.py createsuperuser
```

### Configuraciones adicionales para producción

1. Configurar un servidor web (Nginx, Apache)
2. Usar un servidor WSGI (Gunicorn, uWSGI)
3. Configurar HTTPS
4. Usar una base de datos más robusta (PostgreSQL, MySQL)

### Ejemplo con Gunicorn

```bash
pip install gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```