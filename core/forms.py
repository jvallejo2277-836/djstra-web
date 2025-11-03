from django import forms
from django.core.exceptions import ValidationError
from .models import Graph, Node, Edge


class GraphForm(forms.ModelForm):
    """Formulario para crear/editar grafos"""
    class Meta:
        model = Graph
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Nombre del grafo (ej: Red de Transporte)',
                'class': 'form-control'
            }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Descripción opcional del grafo',
                'class': 'form-control',
                'rows': 3
            })
        }


class NodeForm(forms.ModelForm):
    """Formulario para crear/editar nodos"""
    class Meta:
        model = Node
        fields = ['name', 'is_source']
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Nombre del nodo (ej: A)',
                'class': 'form-control'
            }),
            'is_source': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }
    
    def __init__(self, *args, **kwargs):
        self.graph = kwargs.pop('graph', None)
        super().__init__(*args, **kwargs)
        # Si estamos editando, mostrar si es el nodo origen actual
        if self.instance and self.instance.pk:
            self.fields['is_source'].help_text = "Marcar como nodo origen para el algoritmo de Dijkstra"

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.graph:
            instance.graph = self.graph
        if commit:
            instance.save()
        return instance


class EdgeForm(forms.ModelForm):
    """Formulario para crear/editar arcos"""
    class Meta:
        model = Edge
        fields = ['from_node', 'to_node', 'weight', 'directed']
        widgets = {
            'from_node': forms.Select(attrs={'class': 'form-select'}),
            'to_node': forms.Select(attrs={'class': 'form-select'}),
            'weight': forms.NumberInput(attrs={
                'step': '0.1',
                'min': '0.1',
                'class': 'form-control'
            }),
            'directed': forms.CheckboxInput(attrs={'class': 'form-check-input'})
        }
    
    def __init__(self, *args, **kwargs):
        self.graph = kwargs.pop('graph', None)
        super().__init__(*args, **kwargs)
        
        # Filtrar nodos solo del grafo activo
        if self.graph:
            nodes_queryset = Node.objects.filter(graph=self.graph).order_by('name')
            self.fields['from_node'].queryset = nodes_queryset
            self.fields['to_node'].queryset = nodes_queryset
        
        # Ayuda contextual
        self.fields['weight'].help_text = "Peso/costo del arco (debe ser mayor a 0)"
        self.fields['directed'].help_text = "Desmarcar para crear arco bidireccional"
    
    def clean(self):
        cleaned_data = super().clean()
        from_node = cleaned_data.get('from_node')
        to_node = cleaned_data.get('to_node')
        weight = cleaned_data.get('weight')
        directed = cleaned_data.get('directed')

        if from_node and to_node:
            if from_node == to_node:
                raise ValidationError("Un nodo no puede conectarse consigo mismo")

            if from_node.graph != to_node.graph:
                raise ValidationError("Los nodos deben pertenecer al mismo grafo")

            # Validar duplicados
            qs = Edge.objects.filter(
                graph=from_node.graph,
                from_node=from_node,
                to_node=to_node,
                directed=directed
            )
            # Si es edición, excluir el propio objeto
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise ValidationError("Ya existe un arco con esos nodos y dirección.")

        if weight is not None and weight <= 0:
            raise ValidationError("El peso debe ser mayor a 0")

        return cleaned_data
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.graph:
            instance.graph = self.graph
        if commit:
            instance.save()
        return instance


class SourceNodeForm(forms.Form):
    """Formulario para cambiar nodo origen"""
    source_node = forms.ModelChoiceField(
        queryset=Node.objects.none(),
        empty_label="Seleccionar nodo origen",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    def __init__(self, *args, **kwargs):
        graph = kwargs.pop('graph', None)
        super().__init__(*args, **kwargs)
        
        if graph:
            self.fields['source_node'].queryset = Node.objects.filter(graph=graph).order_by('name')


class DeleteNodeForm(forms.Form):
    """Formulario para eliminar nodo con selección de nuevo origen"""
    new_source_node = forms.ModelChoiceField(
        queryset=Node.objects.none(),
        empty_label="Seleccionar nuevo nodo origen",
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    def __init__(self, *args, **kwargs):
        graph = kwargs.pop('graph', None)
        exclude_node = kwargs.pop('exclude_node', None)
        super().__init__(*args, **kwargs)
        
        if graph:
            queryset = Node.objects.filter(graph=graph).order_by('name')
            if exclude_node:
                queryset = queryset.exclude(pk=exclude_node.pk)
            self.fields['new_source_node'].queryset = queryset


class ShortestPathForm(forms.Form):
    """Formulario para calcular la ruta más corta"""
    target_node = forms.ModelChoiceField(
        queryset=Node.objects.none(),
        label="Nodo de Destino",
        widget=forms.Select(attrs={
            'class': 'form-control',
            'placeholder': 'Selecciona el nodo destino'
        }),
        help_text="Selecciona el nodo al que quieres calcular la ruta más corta"
    )
    
    def __init__(self, *args, **kwargs):
        graph = kwargs.pop('graph', None)
        source_node = kwargs.pop('source_node', None)
        super().__init__(*args, **kwargs)
        
        if graph:
            queryset = Node.objects.filter(graph=graph).order_by('name')
            if source_node:
                # Excluir el nodo origen de las opciones
                queryset = queryset.exclude(pk=source_node.pk)
            self.fields['target_node'].queryset = queryset
