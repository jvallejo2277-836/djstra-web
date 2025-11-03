#!/usr/bin/env python
"""
Script para crear datos de prueba en la aplicación Dijkstra Web
Ejecutar: python create_test_data.py
"""

import os
import sys
import django

# Configurar Django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from core.models import Graph, Node, Edge

def create_test_data():
    """Crear datos de prueba para el grafo"""
    
    # Limpiar datos existentes (opcional)
    Graph.objects.all().delete()
    
    # Crear grafo de prueba
    graph = Graph.objects.create(
        name="Grafo de Prueba",
        description="Un grafo de ejemplo para probar el algoritmo de Dijkstra",
        is_active=True
    )
    
    print(f"✅ Grafo creado: {graph.name}")
    
    # Crear nodos con posiciones bien distribuidas
    nodes_data = [
        {"name": "A", "x_position": 100, "y_position": 100, "is_source": True},
        {"name": "B", "x_position": 300, "y_position": 100, "is_source": False},
        {"name": "C", "x_position": 500, "y_position": 100, "is_source": False},
        {"name": "D", "x_position": 200, "y_position": 250, "is_source": False},
        {"name": "E", "x_position": 400, "y_position": 250, "is_source": False},
        {"name": "F", "x_position": 300, "y_position": 400, "is_source": False},
    ]
    
    nodes = {}
    for node_data in nodes_data:
        node = Node.objects.create(
            graph=graph,
            name=node_data["name"],
            x_position=node_data["x_position"],
            y_position=node_data["y_position"],
            is_source=node_data["is_source"]
        )
        nodes[node_data["name"]] = node
        print(f"✅ Nodo creado: {node.name} en ({node.x}, {node.y})")
    
    # Crear arcos con diferentes pesos y tipos
    edges_data = [
        {"from": "A", "to": "B", "weight": 5, "directed": False},
        {"from": "A", "to": "D", "weight": 3, "directed": True},
        {"from": "B", "to": "C", "weight": 2, "directed": False},
        {"from": "B", "to": "E", "weight": 4, "directed": True},
        {"from": "C", "to": "E", "weight": 1, "directed": False},
        {"from": "D", "to": "E", "weight": 6, "directed": False},
        {"from": "D", "to": "F", "weight": 8, "directed": True},
        {"from": "E", "to": "F", "weight": 2, "directed": False},
    ]
    
    for edge_data in edges_data:
        edge = Edge.objects.create(
            from_node=nodes[edge_data["from"]],
            to_node=nodes[edge_data["to"]],
            weight=edge_data["weight"],
            directed=edge_data["directed"]
        )
        direction = "→" if edge.directed else "↔"
        print(f"✅ Arco creado: {edge.from_node.name} {direction} {edge.to_node.name} (peso: {edge.weight})")
    
    print(f"\n🎉 Datos de prueba creados exitosamente!")
    print(f"📊 Grafo: {graph.name}")
    print(f"🔵 Nodos: {graph.nodes.count()}")
    print(f"↔️ Arcos: {graph.edges.count()}")
    print(f"🎯 Nodo origen: {graph.nodes.filter(is_source=True).first().name}")
    print(f"\n🌐 Abre tu navegador en: http://127.0.0.1:8000/")
    print(f"📊 Ver grafo: http://127.0.0.1:8000/grafo/ver/")
    print(f"🎯 Calcular ruta: http://127.0.0.1:8000/ruta/")

if __name__ == "__main__":
    create_test_data()