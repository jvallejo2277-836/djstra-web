from django.urls import path
from . import views

urlpatterns = [
    # Página principal y gestión de grafos
    path("", views.home, name="home"),
    path("grafo/crear/", views.graph_create, name="graph_create"),
    path("grafo/<int:pk>/activar/", views.graph_activate, name="graph_activate"),
    path("grafo/<int:pk>/eliminar/", views.graph_delete, name="graph_delete"),
    
    # Gestión de nodos
    path("nodos/", views.nodes_manage, name="nodes_manage"),
    path("nodos/<int:pk>/editar/", views.node_edit, name="node_edit"),
    path("nodos/<int:pk>/eliminar/", views.node_delete, name="node_delete"),
    path("nodos/cambiar-origen/", views.change_source_node, name="change_source_node"),
    
    # Gestión de arcos
    path("arcos/", views.edges_manage, name="edges_manage"),
    path("arcos/<int:pk>/editar/", views.edge_edit, name="edge_edit"),
    path("arcos/<int:pk>/eliminar/", views.edge_delete, name="edge_delete"),
    path("arcos/<int:pk>/cambiar-direccion/", views.edge_toggle_direction, name="edge_toggle_direction"),
    
    # Visualización y algoritmos
    path("grafo/ver/", views.graph_view, name="graph_view"),
    path("ruta/", views.shortest_path_view, name="shortest_path"),
    
    # URLs de compatibilidad (deprecadas)
    path("nodos/nuevo/", views.nodes_manage, name="create_node"),
    path("arcos/nuevo/", views.edges_manage, name="create_edge"),
    path("grafo/", views.graph_view, name="graph"),
]
