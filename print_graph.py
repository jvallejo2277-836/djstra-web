import os
import django

# Configurar Django antes de importar modelos
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from core.models import Graph, Node, Edge
def print_graph_details(graph_name):
    try:
        graph = Graph.objects.get(name=graph_name)
    except Graph.DoesNotExist:
        print(f"No existe un grafo llamado '{graph_name}'")
        return
    print(f"Grafo: {graph.name} (ID: {graph.id})")
    print("Nodos:")
    for node in Node.objects.filter(graph=graph):
        print(f"  - {node.id}: {node.name}")
    print("Arcos:")
    for edge in Edge.objects.filter(graph=graph):
        arrow = '->' if edge.directed else '<->'
        print(f"  - {edge.id}: {edge.from_node.name} {arrow} {edge.to_node.name} (peso: {edge.weight}, dirigido: {edge.directed})")

if __name__ == "__main__":
    print_graph_details("grafo")
