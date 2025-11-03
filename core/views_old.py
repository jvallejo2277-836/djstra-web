"""
Vistas para la aplicación de grafos con algoritmo de Dijkstra
Incluye manejo de múltiples grafos, nodos y arcos con funcionalidades avanzadas
"""

import math as _m
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.urls import reverse
from django.core.exceptions import ValidationError

from .forms import (
    GraphForm, NodeForm, EdgeForm, SourceNodeForm, DeleteNodeForm, ShortestPathForm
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
    
    return render(request, "graph_create.html", {"form": form})


def graph_activate(request, pk):
    """Activar un grafo específico"""
    graph = get_object_or_404(Graph, pk=pk)
    Graph.objects.update(is_active=False)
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
        
        if was_active:
            next_graph = Graph.objects.first()
            if next_graph:
                next_graph.is_active = True
                next_graph.save()
        
        messages.success(request, f"Grafo '{graph_name}' eliminado.")
        return redirect("home")
    
    return render(request, "confirm_delete.html", {
        "object": graph,
        "object_type": "grafo",
        "cancel_url": reverse("home")
    })


def nodes_manage(request):
    """Vista principal para gestión de nodos"""
    active_graph = Graph.get_active_graph()
    
    if not active_graph:
        messages.warning(request, "Debe crear y activar un grafo primero.")
        return redirect("home")
    
    if request.method == "POST":
        form = NodeForm(request.POST, graph=active_graph)
        if form.is_valid():
            form.save()
            messages.success(request, "Nodo creado correctamente.")
            return redirect("nodes_manage")
    else:
        form = NodeForm(graph=active_graph)
    
    nodes = active_graph.nodes.all()
    source_node = nodes.filter(is_source=True).first()
    
    return render(request, "nodes_manage.html", {
        "form": form,
        "nodes": nodes,
        "source_node": source_node,
        "active_graph": active_graph
    })


def node_edit(request, pk):
    """Editar un nodo"""
    node = get_object_or_404(Node, pk=pk)
    active_graph = Graph.get_active_graph()
    
    if node.graph != active_graph:
        messages.error(request, "No puede editar nodos de un grafo inactivo.")
        return redirect("nodes_manage")
    
    if request.method == "POST":
        form = NodeForm(request.POST, instance=node, graph=active_graph)
        if form.is_valid():
            form.save()
            messages.success(request, "Nodo actualizado correctamente.")
            return redirect("nodes_manage")
    else:
        form = NodeForm(instance=node, graph=active_graph)
    
    return render(request, "node_edit.html", {
        "form": form,
        "node": node,
        "active_graph": active_graph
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
            active_graph.nodes.update(is_source=False)
            new_source.is_source = True
            new_source.save()
            
            messages.success(request, 
                           f"Nodo origen cambiado a '{new_source.name}'.")
            return redirect("nodes_manage")
    else:
        form = SourceNodeForm(graph=active_graph)
    
    current_source = active_graph.nodes.filter(is_source=True).first()
    
    return render(request, "change_source.html", {
        "form": form,
        "current_source": current_source,
        "active_graph": active_graph
    })


def edges_manage(request):
    """Vista principal para gestión de arcos"""
    active_graph = Graph.get_active_graph()
    
    if not active_graph:
        messages.warning(request, "Debe crear y activar un grafo primero.")
        return redirect("home")
    
    if request.method == "POST":
        form = EdgeForm(request.POST, graph=active_graph)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, "Arco creado correctamente.")
                return redirect("edges_manage")
            except ValidationError as e:
                messages.error(request, str(e))
    else:
        form = EdgeForm(graph=active_graph)
    
    edges = active_graph.edges.select_related("from_node", "to_node")
    
    return render(request, "edges_manage.html", {
        "form": form,
        "edges": edges,
        "active_graph": active_graph
    })


def edge_edit(request, pk):
    """Editar un arco"""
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
                messages.success(request, "Arco actualizado correctamente.")
                return redirect("edges_manage")
            except ValidationError as e:
                messages.error(request, str(e))
    else:
        form = EdgeForm(instance=edge, graph=active_graph)
    
    return render(request, "edge_edit.html", {
        "form": form,
        "edge": edge,
        "active_graph": active_graph
    })


def edge_delete(request, pk):
    """Eliminar un arco"""
    edge = get_object_or_404(Edge, pk=pk)
    active_graph = Graph.get_active_graph()
    
    if edge.graph != active_graph:
        messages.error(request, "No puede eliminar arcos de un grafo inactivo.")
        return redirect("edges_manage")
    
    if request.method == "POST":
        edge_str = str(edge)
        edge.delete()
        messages.success(request, f"Arco '{edge_str}' eliminado.")
        return redirect("edges_manage")
    
    return render(request, "confirm_delete.html", {
        "object": edge,
        "object_type": "arco",
        "cancel_url": reverse("edges_manage")
    })


def edge_toggle_direction(request, pk):
    """Cambiar la dirección de un arco (dirigido/no dirigido)"""
    edge = get_object_or_404(Edge, pk=pk)
    active_graph = Graph.get_active_graph()
    
    if edge.graph != active_graph:
        messages.error(request, 
                      "No puede modificar arcos de un grafo inactivo.")
        return redirect("edges_manage")
    
    edge.directed = not edge.directed
    edge.save()
    
    direction = "dirigido" if edge.directed else "no dirigido"
    messages.success(request, f"Arco cambiado a '{direction}'.")
    
    return redirect("edges_manage")


def graph_view(request):
    """Vista de visualización del grafo"""
    active_graph = Graph.get_active_graph()
    
    if not active_graph:
        messages.warning(request, "Debe crear y activar un grafo primero.")
        return redirect("home")
    
    nodes = active_graph.nodes.all()
    edges = active_graph.edges.select_related("from_node", "to_node")
    source_node = nodes.filter(is_source=True).first()
    
    # Procesar datos para mejor renderizado en template
    processed_edges = []
    for edge in edges:
        processed_edges.append({
            'from_node': edge.from_node,
            'to_node': edge.to_node,
            'weight': edge.weight,
            'directed': edge.directed,
            'mid_x': (edge.from_node.x + edge.to_node.x) // 2,
            'mid_y': (edge.from_node.y + edge.to_node.y) // 2,
        })
    
    return render(request, "graph.html", {
        "nodes": nodes,
        "edges": edges,
        "processed_edges": processed_edges,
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
                
                # Ejecutar Dijkstra
                distance, path, reachable = dijkstra(
                    graph_dict, source_node.name, target_node.name
                )
                
                if reachable and path:
                    # Convertir nombres de nodos a objetos Node
                    path_result = []
                    for node_name in path:
                        node_obj = active_graph.nodes.get(name=node_name)
                        path_result.append(node_obj)
                    
                    total_distance = distance
                    
                    # Calcular todas las distancias desde el origen
                    distances = {}
                    all_nodes = active_graph.nodes.all()
                    for node in all_nodes:
                        dist, _, reach = dijkstra(
                            graph_dict, source_node.name, node.name
                        )
                        distances[node.name] = dist if reach else 999999
                    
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
    
    # Estadísticas del grafo
    total_nodes = active_graph.nodes.count()
    total_edges = active_graph.edges.count()
    
    return render(request, "shortest_path.html", {
        "form": form,
        "active_graph": active_graph,
        "source_node": source_node,
        "target_node": target_node,
        "path_result": path_result,
        "total_distance": total_distance,
        "distances": distances,
        "error_message": error_message,
        "total_nodes": total_nodes,
        "total_edges": total_edges,
    })


def _render_svg(nodes, edges, path_nodes, source_node=None):
    """Generar visualización SVG del grafo con el camino resaltado"""
    W, H = 520, 520
    cx, cy = W/2, H/2
    R = 160
    NODE_R = 16
    GAP = 4
    
    pos = {}
    N = max(len(nodes), 1)
    for i, n in enumerate(nodes):
        ang = 2 * _m.pi * i / N
        x = cx + R * _m.cos(ang)
        y = cy + R * _m.sin(ang)
        pos[n] = (x, y)
    
    path_pairs = set()
    for i in range(len(path_nodes)-1):
        a, b = path_nodes[i], path_nodes[i+1]
        path_pairs.add((a, b))
        path_pairs.add((b, a))
    
    parts = [
        f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        'xmlns="http://www.w3.org/2000/svg">',
        '<defs>',
        '  <marker id="arrow-gray" markerUnits="userSpaceOnUse" '
        'viewBox="0 0 14 14" refX="12" refY="7" markerWidth="14" '
        'markerHeight="14" orient="auto">',
        '    <path d="M0,0 L14,7 L0,14 Z" fill="#666" stroke="#666" />',
        '  </marker>',
        '  <marker id="arrow-red" markerUnits="userSpaceOnUse" '
        'viewBox="0 0 14 14" refX="12" refY="7" markerWidth="14" '
        'markerHeight="14" orient="auto">',
        '    <path d="M0,0 L14,7 L0,14 Z" fill="#d33" stroke="#d33" />',
        '  </marker>',
        '</defs>',
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="#f6f7fb" '
        'rx="12" />'
    ]
    
    for e in edges:
        x1, y1 = pos[e.from_node.name]
        x2, y2 = pos[e.to_node.name]
        
        dx, dy = (x2 - x1), (y2 - y1)
        d = (dx*dx + dy*dy) ** 0.5 if (dx or dy) else 0.0
        if d > 0:
            ux, uy = dx/d, dy/d
        else:
            ux, uy = 0.0, 0.0
        
        start_offset = NODE_R + GAP
        end_offset = NODE_R + GAP
        x1a, y1a = x1 + ux*start_offset, y1 + uy*start_offset
        x2a, y2a = x2 - ux*end_offset, y2 - uy*end_offset
        
        on_path = (e.from_node.name, e.to_node.name) in path_pairs
        stroke = "#d33" if on_path else "#aaa"
        stroke_width = "3" if on_path else "2"
        
        marker = ""
        if e.directed:
            marker_id = "arrow-red" if on_path else "arrow-gray"
            marker = f' marker-end="url(#{marker_id})"'
        
        parts.append(
            f'<line x1="{x1a:.1f}" y1="{y1a:.1f}" x2="{x2a:.1f}" '
            f'y2="{y2a:.1f}" stroke="{stroke}" stroke-width="{stroke_width}" '
            f'stroke-linecap="round"{marker} />'
        )
        
        mx, my = (x1a + x2a)/2.0, (y1a + y2a)/2.0
        parts.append(
            f'<text x="{mx:.1f}" y="{my-6:.1f}" fill="#444" font-size="12" '
            f'text-anchor="middle" dominant-baseline="central" '
            f'font-family="system-ui, Arial">{e.weight}</text>'
        )
    
    for n in nodes:
        x, y = pos[n]
        
        if source_node and n == source_node.name:
            fill_color = "#28a745"
        else:
            fill_color = "#0b5ed7"
        
        parts.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{NODE_R}" '
            f'fill="{fill_color}" />'
        )
        parts.append(
            f'<text x="{x:.1f}" y="{y+5:.1f}" fill="#fff" font-size="12" '
            f'text-anchor="middle" font-family="system-ui, Arial">{n}</text>'
        )
    
    parts.append('</svg>')
    return "".join(parts)


def create_node(request):
    if request.method == "POST":
        form = NodeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Nodo creado correctamente.")
            return redirect("create_node")
    else:
        form = NodeForm()
    nodes = Node.objects.order_by("name")
    return render(request, "nodes_create.html", {"form": form, "nodes": nodes})


def create_edge(request):
    if request.method == "POST":
        form = EdgeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Arco creado correctamente.")
            return redirect("create_edge")
    else:
        form = EdgeForm()
    edges = Edge.objects.select_related("from_node", "to_node").order_by("from_node__name", "to_node__name")
    return render(request, "edges_create.html", {"form": form, "edges": edges})


# Fin del archivo - todas las vistas están definidas arriba


def shortest_path_view(request):
    nodes = list(Node.objects.order_by("name").values_list("name", flat=True))
    result = None
    svg = None
    selected_from = request.GET.get("from") or ""
    selected_to = request.GET.get("to") or ""
    directed_mode = request.GET.get("directed", "1") == "1"

    if selected_from and selected_to and selected_from in nodes and selected_to in nodes:
        graph = build_graph(directed=directed_mode)
        distance, path, reachable = dijkstra(graph, selected_from, selected_to)
        result = {
            "from": selected_from,
            "to": selected_to,
            "distance": None if not reachable else distance,
            "path": path,
            "reachable": reachable,
        }
        svg = _render_svg(nodes, list(Edge.objects.select_related("from_node","to_node")), path)

        if not reachable:
            messages.warning(request, "No hay ruta alcanzable entre los nodos seleccionados.")

    return render(request, "shortest_path.html", {
        "nodes": nodes,
        "result": result,
        "svg": svg,
        "selected_from": selected_from,
        "selected_to": selected_to,
        "directed_mode": "1" if directed_mode else "0",
    })


def _render_svg(nodes, edges, path_nodes):
    import math as _m
    W, H = 520, 520
    cx, cy = W/2, H/2
    R = 160              # radio del layout circular
    NODE_R = 16          # radio visual del nodo
    GAP = 4              # margen para que la flecha no toque el círculo

    # Layout circular (si luego metes coords x,y, aquí puedes usarlas)
    pos = {}
    N = max(len(nodes), 1)
    for i, n in enumerate(nodes):
        ang = 2 * _m.pi * i / N
        x = cx + R * _m.cos(ang)
        y = cy + R * _m.sin(ang)
        pos[n] = (x, y)

    # Pares de la ruta para resaltar
    path_pairs = set()
    for i in range(len(path_nodes)-1):
        a, b = path_nodes[i], path_nodes[i+1]
        path_pairs.add((a, b))
        path_pairs.add((b, a))  # para coincidir sin importar sentido al comparar

    parts = []
    parts.append(
        f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
        '<defs>'
        # Flecha gris (aristas normales)
        '  <marker id="arrow-gray" markerUnits="userSpaceOnUse" viewBox="0 0 14 14" '
        '          refX="12" refY="7" markerWidth="14" markerHeight="14" orient="auto">'
        '    <path d="M0,0 L14,7 L0,14 Z" fill="#666" stroke="#666" />'
        '  </marker>'
        # Flecha roja (ruta más corta)
        '  <marker id="arrow-red" markerUnits="userSpaceOnUse" viewBox="0 0 14 14" '
        '          refX="12" refY="7" markerWidth="14" markerHeight="14" orient="auto">'
        '    <path d="M0,0 L14,7 L0,14 Z" fill="#d33" stroke="#d33" />'
        '  </marker>'
        '</defs>'
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="#f6f7fb" rx="12" />'
    )

    # Aristas + pesos
    for e in edges:
        x1, y1 = pos[e.from_node.name]
        x2, y2 = pos[e.to_node.name]

        # Vector desde from -> to
        dx, dy = (x2 - x1), (y2 - y1)
        d = (dx*dx + dy*dy) ** 0.5 if (dx or dy) else 0.0
        if d > 0:
            ux, uy = dx/d, dy/d
        else:
            ux, uy = 0.0, 0.0

        # Acortar línea para que no entre al círculo (y se vea la flecha)
        start_offset = NODE_R + GAP
        end_offset   = NODE_R + GAP
        x1a, y1a = x1 + ux*start_offset, y1 + uy*start_offset
        x2a, y2a = x2 - ux*end_offset,   y2 - uy*end_offset

        on_path = (e.from_node.name, e.to_node.name) in path_pairs
        stroke = "#d33" if on_path else "#aaa"
        marker = ""
        if e.directed:
            marker_id = "arrow-red" if on_path else "arrow-gray"
            marker = f' marker-end="url(#{marker_id})"'

        parts.append(
            f'<line x1="{x1a:.1f}" y1="{y1a:.1f}" x2="{x2a:.1f}" y2="{y2a:.1f}" '
            f'stroke="{stroke}" stroke-width="2" stroke-linecap="round"{marker} />'
        )

        # Etiqueta del peso (cerca de la mitad acortada)
        mx, my = (x1a + x2a)/2.0, (y1a + y2a)/2.0
        parts.append(
            f'<text x="{mx:.1f}" y="{my-6:.1f}" fill="#444" font-size="12" '
            f'text-anchor="middle" dominant-baseline="central" '
            f'font-family="system-ui, Arial">{e.weight}</text>'
        )

    # Nodos encima
    for n in nodes:
        x, y = pos[n]
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{NODE_R}" fill="#0b5ed7" />')
        parts.append(
            f'<text x="{x:.1f}" y="{y+5:.1f}" fill="#fff" font-size="12" text-anchor="middle" '
            f'font-family="system-ui, Arial">{n}</text>'
        )

    parts.append('</svg>')
    return "".join(parts)



from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from .forms import NodeForm, EdgeForm
from .models import Node, Edge

# --- NODOS: Editar y Eliminar ---

def node_edit(request, pk):
    node = get_object_or_404(Node, pk=pk)
    if request.method == "POST":
        form = NodeForm(request.POST, instance=node)
        if form.is_valid():
            form.save()
            messages.success(request, "Nodo actualizado correctamente.")
            return redirect("create_node")
    else:
        form = NodeForm(instance=node)
    return render(request, "node_edit.html", {"form": form, "node": node})

def node_delete(request, pk):
    node = get_object_or_404(Node, pk=pk)
    if request.method == "POST":
        node.delete()
        messages.success(request, "Nodo eliminado.")
        return redirect("create_node")
    # GET: mostrar confirmación
    return render(
        request,
        "confirm_delete.html",
        {"object": node, "object_type": "nodo", "cancel_url": reverse("create_node")},
    )

# --- ARCOS: Editar, Eliminar y Toggle Dirección ---

def edge_edit(request, pk):
    edge = get_object_or_404(Edge, pk=pk)
    if request.method == "POST":
        form = EdgeForm(request.POST, instance=edge)
        if form.is_valid():
            form.save()
            messages.success(request, "Arco actualizado correctamente.")
            return redirect("create_edge")
    else:
        form = EdgeForm(instance=edge)
    return render(request, "edge_edit.html", {"form": form, "edge": edge})

def edge_delete(request, pk):
    edge = get_object_or_404(Edge, pk=pk)
    if request.method == "POST":
        edge.delete()
        messages.success(request, "Arco eliminado.")
        return redirect("create_edge")
    return render(
        request,
        "confirm_delete.html",
        {"object": edge, "object_type": "arco", "cancel_url": reverse("create_edge")},
    )

def edge_toggle_direction(request, pk):
    edge = get_object_or_404(Edge, pk=pk)
    edge.directed = not edge.directed
    edge.save()
    messages.success(
        request,
        f"Dirección del arco cambiada a {'dirigido' if edge.directed else 'no dirigido (doble)'}."
    )
    return redirect("create_edge")
