try:
    import os
    import django

    # Configurar Django
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    django.setup()

    from core.models import Graph, Node

    def inspect_database():
        print("\n--- Grafos y Nodos ---")
        for graph in Graph.objects.all():
            print(f"Grafo: {graph.name} (ID: {graph.id})")
            nodes = Node.objects.filter(graph=graph)
            if nodes.exists():
                for node in nodes:
                    print(
                        f"  Nodo: {node.name} (ID: {node.id}, "
                        f"Origen: {node.is_source})"
                    )
            else:
                print("  No hay nodos en este grafo.")

    if __name__ == "__main__":
        inspect_database()

except Exception as e:
    print(f"Error: {e}")