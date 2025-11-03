"""
Vistas para la aplicación de grafos con algoritmo de Dijkstra
Incluye manejo de múltiples grafos, nodos y arcos con funcionalidades avanzadas
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.exceptions import ValidationError

from .forms import (
    GraphForm, NodeForm, EdgeForm, SourceNodeForm, DeleteNodeForm,
    ShortestPathForm
)
from .models import Graph, Node, Edge
from .algorithms import build_graph, dijkstra


def home(request):
    """Vista principal con gestión de grafos"""
    graphs = Graph.objects.all()
    active_graph = Graph.get_active_graph()
    
    # Estadísticas del grafo activo
    stats = {}
    if active_graph:
        stats = {
            'nodes_count': active_graph.nodes.count(),
            'edges_count': active_graph.edges.count(),
            'source_node': active_graph.nodes.filter(is_source=True).first()
        }
    
    return render(request, "home.html", {
        'graphs': graphs,
        'active_graph': active_graph,
        'stats': stats
    })


def graph_create(request):
    """Crear nuevo grafo"""
    if request.method == "POST":
        form = GraphForm(request.POST)
        if form.is_valid():
            graph = form.save(commit=False)
            if not Graph.objects.exists():
                graph.is_active = True
            graph.save()
            messages.success(request, f"Grafo '{graph.name}' creado.")
            return redirect("home")
    else:
        form = GraphForm()
    
    return render(request, "graph_create.html", {
        "form": form
    })


def graph_activate(request, pk):
    """Activar un grafo específico"""
    graph = get_object_or_404(Graph, pk=pk)
    
    # Desactivar todos los otros grafos
    Graph.objects.exclude(pk=pk).update(is_active=False)
    graph.is_active = True
    graph.save()
    
    messages.success(request, f"Grafo '{graph.name}' activado.")
    return redirect("home")


def graph_delete(request, pk):
    """Eliminar un grafo"""
    graph = get_object_or_404(Graph, pk=pk)
    
    if request.method == "POST":
        graph_name = graph.name
        was_active = graph.is_active
        graph.delete()
        
        # Si era el grafo activo, activar otro si existe
        if was_active and Graph.objects.exists():
            Graph.objects.first().is_active = True
            Graph.objects.first().save()
        
        messages.success(request, f"Grafo '{graph_name}' eliminado.")
        return redirect("home")
    
    return render(request, "confirm_delete.html", {
        "object": graph,
        "object_type": "graph"
    })


def nodes_manage(request):
    """Crear y gestionar nodos"""
    active_graph = Graph.get_active_graph()
    
    if not active_graph:
        messages.warning(request, "Debe crear y activar un grafo primero.")
        return redirect("home")
    
    # Manejar el formulario de creación de nodos
    if request.method == "POST":
        form = NodeForm(request.POST, graph=active_graph)
        
        if form.is_valid():
            node = form.save()
            
            # Si es el primer nodo, establecerlo como nodo origen
            if not active_graph.nodes.exclude(pk=node.pk).exists():
                node.is_source = True
                node.save()
                messages.success(
                    request, f"Nodo '{node.name}' creado como nodo origen."
                )
            else:
                messages.success(request, f"Nodo '{node.name}' creado.")
            
            return redirect("nodes_manage")
        else:
            messages.error(request, "Error al crear el nodo. Verifica los datos.")
    else:
        form = NodeForm(graph=active_graph)
    
    nodes = active_graph.nodes.order_by('name')
    source_node = nodes.filter(is_source=True).first()
    
    return render(request, "nodes_manage.html", {
        "form": form,
        "nodes": nodes,
        "source_node": source_node,
        "active_graph": active_graph
    })


def node_edit(request, pk):
    """Editar un nodo existente"""
    node = get_object_or_404(Node, pk=pk)
    active_graph = Graph.get_active_graph()
    
    if node.graph != active_graph:
        messages.error(request, "No puede editar nodos de un grafo inactivo.")
        return redirect("nodes_manage")
    
    if request.method == "POST":
        form = NodeForm(request.POST, instance=node, graph=active_graph)
        if form.is_valid():
            form.save()
            messages.success(request, f"Nodo '{node.name}' actualizado.")
            return redirect("nodes_manage")
    else:
        form = NodeForm(instance=node, graph=active_graph)
    
    # Obtener conexiones para mostrar información
    outgoing_edges = node.edges_from.all()
    incoming_edges = node.edges_to.all()
    
    return render(request, "node_edit.html", {
        "form": form,
        "node": node,
        "outgoing_edges": outgoing_edges,
        "incoming_edges": incoming_edges
    })


def node_delete(request, pk):
    """Eliminar un nodo con validación de nodo origen"""
    node = get_object_or_404(Node, pk=pk)
    active_graph = Graph.get_active_graph()
    
    if node.graph != active_graph:
        messages.error(request, "No puede eliminar nodos de un grafo inactivo.")
        return redirect("nodes_manage")
    
    if request.method == "POST":
        form = DeleteNodeForm(
            request.POST,
            graph=active_graph,
            exclude_node=node
        )
        
        if form.is_valid():
            new_source = form.cleaned_data.get('new_source_node')
            
            if node.is_source and active_graph.nodes.count() > 1:
                if not new_source:
                    messages.error(request, 
                                   "Debe seleccionar un nuevo nodo origen.")
                    return render(request, "node_delete.html", {
                        "form": form,
                        "node": node,
                        "is_source": True
                    })
                else:
                    new_source.is_source = True
                    new_source.save()
            
            node_name = node.name
            node.delete()
            messages.success(request, f"Nodo '{node_name}' eliminado.")
            return redirect("nodes_manage")
    else:
        form = DeleteNodeForm(graph=active_graph, exclude_node=node)
    
    return render(request, "node_delete.html", {
        "form": form,
        "node": node,
        "is_source": node.is_source,
        "remaining_nodes": active_graph.nodes.exclude(pk=node.pk).count()
    })


def change_source_node(request):
    """Cambiar el nodo origen del grafo activo"""
    active_graph = Graph.get_active_graph()
    
    if not active_graph:
        messages.warning(request, "Debe crear y activar un grafo primero.")
        return redirect("home")
    
    if request.method == "POST":
        form = SourceNodeForm(request.POST, graph=active_graph)
        if form.is_valid():
            new_source = form.cleaned_data['source_node']
            
            # Desmarcar el origen actual
            active_graph.nodes.update(is_source=False)
            
            # Marcar el nuevo origen
            new_source.is_source = True
            new_source.save()
            
            messages.success(
                request, f"Nodo origen cambiado a '{new_source.name}'."
            )
            return redirect("nodes_manage")
    else:
        form = SourceNodeForm(graph=active_graph)
    
    return render(request, "change_source.html", {
        "form": form,
        "active_graph": active_graph
    })


def edges_manage(request):
    """Crear y gestionar arcos"""
    active_graph = Graph.get_active_graph()
    
    if not active_graph:
        messages.warning(request, "Debe crear y activar un grafo primero.")
        return redirect("home")
    

    form = None
    if request.method == "POST":
        try:
            form = EdgeForm(request.POST, graph=active_graph)
            if form.is_valid():
                edge = form.save()
                direction = "dirigido" if edge.directed else "bidireccional"
                messages.success(
                    request,
                    f"Arco {direction} creado: {edge.from_node.name} → {edge.to_node.name}"
                )
                return redirect("edges_manage")
        except Exception as e:
            messages.error(request, f"Error al crear el arco: {str(e)}")
            if form is None:
                form = EdgeForm(graph=active_graph)
    if form is None:
        form = EdgeForm(graph=active_graph)

    edges = active_graph.edges.select_related(
        "from_node", "to_node"
    ).order_by("from_node__name")
    
    return render(request, "edges_manage.html", {
        "form": form,
        "edges": edges,
        "active_graph": active_graph
    })


def edge_edit(request, pk):
    """Editar un arco existente"""
    edge = get_object_or_404(Edge, pk=pk)
    active_graph = Graph.get_active_graph()
    
    if edge.graph != active_graph:
        messages.error(request, "No puede editar arcos de un grafo inactivo.")
        return redirect("edges_manage")
    
    if request.method == "POST":
        form = EdgeForm(request.POST, instance=edge, graph=active_graph)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, f"Arco actualizado.")
                return redirect("edges_manage")
            except ValidationError as e:
                messages.error(request, str(e))
    else:
        form = EdgeForm(instance=edge, graph=active_graph)
    
    return render(request, "edge_edit.html", {
        "form": form,
        "edge": edge
    })


def edge_delete(request, pk):
    """Eliminar un arco"""
    edge = get_object_or_404(Edge, pk=pk)
    active_graph = Graph.get_active_graph()
    
    if edge.graph != active_graph:
        messages.error(request, "No puede eliminar arcos de un grafo inactivo.")
        return redirect("edges_manage")
    
    if request.method == "POST":
        edge_desc = f"{edge.from_node.name} → {edge.to_node.name}"
        edge.delete()
        messages.success(request, f"Arco '{edge_desc}' eliminado.")
        return redirect("edges_manage")
    
    return render(request, "confirm_delete.html", {
        "object": edge,
        "object_type": "edge"
    })


def edge_toggle_direction(request, pk):
    """Cambiar la dirección de un arco (dirigido <-> bidireccional)"""
    edge = get_object_or_404(Edge, pk=pk)
    active_graph = Graph.get_active_graph()
    
    if edge.graph != active_graph:
        messages.error(request, "No puede modificar arcos de un grafo inactivo.")
        return redirect("edges_manage")
    
    edge.directed = not edge.directed
    edge.save()
    
    direction = "dirigido" if edge.directed else "bidireccional"
    messages.success(request, f"Arco cambiado a {direction}.")
    return redirect("edges_manage")


def graph_view(request):
    """Vista de visualización del grafo"""
    active_graph = Graph.get_active_graph()
    
    if not active_graph:
        messages.warning(request, "Debe crear y activar un grafo primero.")
        return redirect("home")
    
    nodes = list(active_graph.nodes.all())
    edges = active_graph.edges.select_related("from_node", "to_node")
    source_node = None
    if nodes:
        source_node = next((n for n in nodes if n.is_source), None)
    
    # Calcular posiciones circulares para los nodos
    import math
    n = len(nodes)
    center_x, center_y = 400, 300
    radius = min(center_x, center_y) - 60
    node_positions = {}
    for i, node in enumerate(nodes):
        angle = 2 * math.pi * i / n if n > 0 else 0
        x = int(center_x + radius * math.cos(angle))
        y = int(center_y + radius * math.sin(angle))
        node_positions[node.id] = {'x': x, 'y': y, 'name': node.name, 'is_source': node.is_source}
    
    # Procesar datos para mejor renderizado en template
    processed_edges = []
    NODE_RADIUS = 25
    # Obtener la ruta más corta si está en sesión
    shortest_path_edges = set()
    path = request.session.get('shortest_path', None)
    if path and isinstance(path, list) and len(path) > 1:
        for i in range(len(path) - 1):
            shortest_path_edges.add((path[i], path[i+1]))
            shortest_path_edges.add((path[i+1], path[i]))  # Para bidireccional

    for edge in edges:
        from_pos = node_positions[edge.from_node.id]
        to_pos = node_positions[edge.to_node.id]
        # Calcular el vector de la línea
        dx = to_pos['x'] - from_pos['x']
        dy = to_pos['y'] - from_pos['y']
        dist = math.hypot(dx, dy)
        if dist == 0:
            # Evitar división por cero
            ux, uy = 0, 0
        else:
            ux, uy = dx / dist, dy / dist
        # Ajustar los extremos para que terminen en el borde del nodo
        x1 = int(from_pos['x'] + ux * NODE_RADIUS)
        y1 = int(from_pos['y'] + uy * NODE_RADIUS)
        x2 = int(to_pos['x'] - ux * NODE_RADIUS)
        y2 = int(to_pos['y'] - uy * NODE_RADIUS)
        is_shortest = False
        if (edge.from_node.name, edge.to_node.name) in shortest_path_edges:
            is_shortest = True
        edge_data = {
            'from_node': {'x': x1, 'y': y1},
            'to_node': {'x': x2, 'y': y2},
            'weight': edge.weight,
            'directed': edge.directed,
            'mid_x': (x1 + x2) // 2,
            'mid_y': (y1 + y2) // 2,
            'marker_start': None,
            'marker_end': None,
            'is_shortest': is_shortest,
        }
        if edge.directed:
            edge_data['marker_end'] = 'arrowhead'
        else:
            edge_data['marker_start'] = 'arrowhead'
            edge_data['marker_end'] = 'arrowhead'
        processed_edges.append(edge_data)
    
    return render(request, "graph.html", {
        "nodes": nodes,
        "edges": edges,
        "processed_edges": processed_edges,
        "node_positions": node_positions,
        "source_node": source_node,
        "active_graph": active_graph
    })


def shortest_path_view(request):
    """Vista para calcular y mostrar el camino más corto"""
    active_graph = Graph.get_active_graph()
    
    if not active_graph:
        messages.warning(request, "Debe crear y activar un grafo primero.")
        return redirect("home")
    
    source_node = active_graph.nodes.filter(is_source=True).first()
    if not source_node:
        messages.error(request, "Debe definir un nodo origen primero.")
        return redirect("nodes_manage")
    
    form = ShortestPathForm(graph=active_graph, source_node=source_node)
    path_result = None
    target_node = None
    total_distance = None
    distances = None
    all_paths = None
    error_message = None
    
    if request.method == "POST":
        form = ShortestPathForm(
            request.POST, 
            graph=active_graph, 
            source_node=source_node
        )
        if form.is_valid():
            target_node = form.cleaned_data['target_node']
            try:
                # Construir el grafo para el algoritmo
                graph_dict = build_graph(graph=active_graph, directed=True)
                # Ejecutar Dijkstra para un destino específico
                distance, path, reachable = dijkstra(
                    graph_dict, source_node.name, target_node.name
                )
                if reachable and path:
                    path_result = []
                    for node_name in path:
                        node_obj = active_graph.nodes.get(name=node_name)
                        path_result.append(node_obj)
                    total_distance = distance
                    # Calcular todas las distancias y caminos desde el origen
                    from core.algorithms import dijkstra_all_paths
                    all_paths = dijkstra_all_paths(graph_dict, source_node.name)
                    distances = {k: v[0] for k, v in all_paths.items()}
                    # Guardar la ruta en la sesión para resaltado en el grafo
                    request.session['shortest_path'] = path
                    messages.success(
                        request,
                        f"Ruta encontrada: {' → '.join(path)} "
                        f"(Distancia: {distance})"
                    )
                else:
                    error_message = (
                        f"No existe una ruta desde '{source_node.name}' "
                        f"hasta '{target_node.name}'"
                    )
                    messages.error(request, error_message)
            except Exception as e:
                error_message = f"Error al calcular la ruta: {str(e)}"
                messages.error(request, error_message)
    else:
        # GET: calcular todos los caminos desde el origen
        graph_dict = build_graph(graph=active_graph, directed=True)
        from core.algorithms import dijkstra_all_paths
        all_paths = dijkstra_all_paths(graph_dict, source_node.name)
        distances = {k: v[0] for k, v in all_paths.items()}
    
    # Estadísticas del grafo
    total_nodes = active_graph.nodes.count()
    nodes = list(active_graph.nodes.all())
    edges = active_graph.edges.select_related("from_node", "to_node")
    processed_edges = []
    NODE_RADIUS = 25
    if nodes:
        # Calcular posiciones circulares para los nodos
        import math
        n = len(nodes)
        center_x, center_y = 400, 300
        radius = min(center_x, center_y) - 60
        node_positions = {}
        for i, node in enumerate(nodes):
            angle = 2 * math.pi * i / n if n > 0 else 0
            x = int(center_x + radius * math.cos(angle))
            y = int(center_y + radius * math.sin(angle))
            node_positions[node.id] = {'x': x, 'y': y, 'name': node.name, 'is_source': node.is_source}

        # Marcar todos los arcos que forman parte de algún camino más corto
        shortest_path_edges = set()
        if all_paths:
            for destino, (dist, camino) in all_paths.items():
                for i in range(len(camino) - 1):
                    shortest_path_edges.add((camino[i], camino[i+1]))
                    shortest_path_edges.add((camino[i+1], camino[i]))  # Para bidireccional

        for edge in edges:
            from_pos = node_positions[edge.from_node.id]
            to_pos = node_positions[edge.to_node.id]
            dx = to_pos['x'] - from_pos['x']
            dy = to_pos['y'] - from_pos['y']
            dist = math.hypot(dx, dy)
            if dist == 0:
                ux, uy = 0, 0
            else:
                ux, uy = dx / dist, dy / dist
            x1 = int(from_pos['x'] + ux * NODE_RADIUS)
            y1 = int(from_pos['y'] + uy * NODE_RADIUS)
            x2 = int(to_pos['x'] - ux * NODE_RADIUS)
            y2 = int(to_pos['y'] - uy * NODE_RADIUS)
            is_shortest = False
            if (edge.from_node.name, edge.to_node.name) in shortest_path_edges:
                is_shortest = True
            edge_data = {
                'from_node': {'x': x1, 'y': y1},
                'to_node': {'x': x2, 'y': y2},
                'weight': edge.weight,
                'directed': edge.directed,
                'mid_x': (x1 + x2) // 2,
                'mid_y': (y1 + y2) // 2,
                'marker_start': None,
                'marker_end': None,
                'is_shortest': is_shortest,
            }
            if edge.directed:
                edge_data['marker_end'] = 'arrowhead'
            else:
                edge_data['marker_start'] = 'arrowhead'
                edge_data['marker_end'] = 'arrowhead'
            processed_edges.append(edge_data)
    else:
        request.session.pop('shortest_path', None)
        node_positions = {}
        processed_edges = []

    return render(request, "shortest_path.html", {
        "form": form,
        "active_graph": active_graph,
        "source_node": source_node,
        "target_node": target_node,
        "path_result": path_result,
        "total_distance": total_distance,
        "distances": distances,
        "all_paths": all_paths,
        "error_message": error_message,
        "total_nodes": total_nodes,
        "total_edges": edges.count() if edges else 0,
        "node_positions": node_positions,
        "processed_edges": processed_edges,
    })