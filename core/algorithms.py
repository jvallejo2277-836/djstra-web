import math
from typing import Dict, List, Tuple, Optional
from .models import Graph, Node, Edge

def dijkstra_all_paths(graph_dict: Dict[str, List[Tuple[str, float]]], start: str) -> Dict[str, Tuple[float, List[str]]]:
    """
    Calcula el camino más corto desde el nodo 'start' a todos los demás nodos usando Dijkstra.
    Devuelve un diccionario: {nodo_destino: (distancia, camino)}
    """
    distances: Dict[str, float] = {node: math.inf for node in graph_dict}
    previous: Dict[str, Optional[str]] = {node: None for node in graph_dict}
    distances[start] = 0.0
    visited = set()
    while len(visited) < len(graph_dict):
        current = None
        min_distance = math.inf
        for node in graph_dict:
            if node not in visited and distances[node] < min_distance:
                current = node
                min_distance = distances[node]
        if current is None or distances[current] == math.inf:
            break
        visited.add(current)
        for neighbor, weight in graph_dict[current]:
            if neighbor in visited:
                continue
            new_distance = distances[current] + weight
            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous[neighbor] = current
    all_paths = {}
    for node in graph_dict:
        if node == start:
            all_paths[node] = (0.0, [start])
        elif distances[node] == math.inf:
            all_paths[node] = (math.inf, [])
        else:
            path = []
            current = node
            while current is not None:
                path.append(current)
                current = previous[current]
            path.reverse()
            all_paths[node] = (distances[node], path)
    return all_paths

def dijkstra(graph_dict: Dict[str, List[Tuple[str, float]]], start: str, goal: str) -> Tuple[float, List[str], bool]:
    """
    Implementación del algoritmo de Dijkstra para encontrar el camino más corto entre start y goal.
    Returns: (distancia, camino, es_alcanzable)
    """
    if not graph_dict or start not in graph_dict or goal not in graph_dict:
        return math.inf, [], False
    if start == goal:
        return 0.0, [start], True
    distances: Dict[str, float] = {node: math.inf for node in graph_dict}
    previous: Dict[str, Optional[str]] = {node: None for node in graph_dict}
    distances[start] = 0.0
    visited = set()
    while len(visited) < len(graph_dict):
        current = None
        min_distance = math.inf
        for node in graph_dict:
            if node not in visited and distances[node] < min_distance:
                current = node
                min_distance = distances[node]
        if current is None or distances[current] == math.inf:
            break
        visited.add(current)
        for neighbor, weight in graph_dict[current]:
            if neighbor in visited:
                continue
            new_distance = distances[current] + weight
            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous[neighbor] = current
    path = []
    current = goal
    if distances[goal] == math.inf:
        return math.inf, [], False
    while current is not None:
        path.append(current)
        current = previous[current]
    path.reverse()
    return distances[goal], path, True

def build_graph(graph: Graph, directed: bool = True) -> Dict[str, List[Tuple[str, float]]]:
    """
    Construye el diccionario de adyacencia del grafo desde el modelo Graph.
    """
    graph_dict: Dict[str, List[Tuple[str, float]]] = {}
    for node in graph.nodes.all():
        graph_dict[node.name] = []
    for edge in graph.edges.all():
        # Si la arista es dirigida, solo de from_node a to_node
        if edge.directed:
            graph_dict[edge.from_node.name].append((edge.to_node.name, edge.weight))
        else:
            # Si es no dirigida, agregar en ambos sentidos
            graph_dict[edge.from_node.name].append((edge.to_node.name, edge.weight))
            graph_dict[edge.to_node.name].append((edge.from_node.name, edge.weight))
    return graph_dict

def graph_stats(graph: Graph = None) -> Dict:
    """
    Devuelve estadísticas básicas del grafo.
    """
    if graph is None:
        graph = Graph.get_active_graph()
        if not graph:
            return {}
    nodes_count = graph.nodes.count()
    edges_count = graph.edges.count()
    directed_edges = graph.edges.filter(directed=True).count()
    undirected_edges = edges_count - directed_edges
    total_degree = directed_edges + (undirected_edges * 2)
    avg_degree = total_degree / nodes_count if nodes_count > 0 else 0
    return {
        'nodes_count': nodes_count,
        'edges_count': edges_count,
        'directed_edges': directed_edges,
        'undirected_edges': undirected_edges,
        'average_degree': round(avg_degree, 2),
        'density': round(edges_count / (nodes_count * (nodes_count - 1)) * 2, 3) if nodes_count > 1 else 0
    }

def validate_graph_connectivity(graph: Graph = None) -> Dict:
    """
    Valida la conectividad del grafo desde el nodo origen.
    """
    if graph is None:
        graph = Graph.get_active_graph()
        if not graph:
            return {'error': 'No hay grafo activo'}
    source_node = graph.nodes.filter(is_source=True).first()
    if not source_node:
        return {'error': 'No hay nodo origen definido'}
    graph_dict = build_graph(graph, directed=True)
    all_nodes = list(graph_dict.keys())
    reachable_nodes = []
    unreachable_nodes = []
    for target_node in all_nodes:
        if target_node != source_node.name:
            _, _, is_reachable = dijkstra(graph_dict, source_node.name, target_node)
            if is_reachable:
                reachable_nodes.append(target_node)
            else:
                unreachable_nodes.append(target_node)
    return {
        'source_node': source_node.name,
        'total_nodes': len(all_nodes),
        'reachable_count': len(reachable_nodes),
        'unreachable_count': len(unreachable_nodes),
        'reachable_nodes': reachable_nodes,
        'unreachable_nodes': unreachable_nodes,
        'is_fully_connected': len(unreachable_nodes) == 0
    }