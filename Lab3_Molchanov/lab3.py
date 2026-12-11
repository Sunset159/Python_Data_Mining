import matplotlib.pyplot as plt
import networkx as nx

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']

G = nx.DiGraph()

concepts = ["Велосипед", "Горный велосипед", "Шоссейный велосипед", 
            "Рама", "Колесо", "Тормоз", "Механический тормоз", 
            "Гидравлический тормоз", "Трансмиссия", "Цепь", "Обод"]
instances = ["Trek Marlin 5", "Shimano Deore"]

G.add_nodes_from(concepts, type="concept")
G.add_nodes_from(instances, type="instance")

# --- СВЯЗИ ---
# is_a (классификация)
G.add_edge("Горный велосипед", "Велосипед", label="is_a")
G.add_edge("Шоссейный велосипед", "Велосипед", label="is_a")
G.add_edge("Механический тормоз", "Тормоз", label="is_a")
G.add_edge("Гидравлический тормоз", "Тормоз", label="is_a")

# part_of (состав)
G.add_edge("Рама", "Велосипед", label="part_of")
G.add_edge("Колесо", "Велосипед", label="part_of")
G.add_edge("Тормоз", "Велосипед", label="part_of")
G.add_edge("Трансмиссия", "Велосипед", label="part_of")
G.add_edge("Обод", "Колесо", label="part_of")
G.add_edge("Цепь", "Трансмиссия", label="part_of")

# instance_of (конкретные объекты)
G.add_edge("Trek Marlin 5", "Горный велосипед", label="instance_of")
G.add_edge("Shimano Deore", "Гидравлический тормоз", label="instance_of")

node_colors = ['#a0c4ff' if G.nodes[n]['type'] == 'concept' else '#b9fbc0' for n in G.nodes]

plt.figure(figsize=(18, 12))

# Вручную задаем координаты (x, y), чтобы узлы не пересекались
pos = {
    "Велосипед": (0, 5),
    
    # Левая ветка
    "Горный велосипед": (-5, 3),
    "Колесо": (-9, 3),
    "Рама": (-12, 1),
    "Обод": (-9, 1),
    "Trek Marlin 5": (-5, 1),
    
    # Правая ветка
    "Шоссейный велосипед": (5, 3),
    "Тормоз": (10, 3),
    "Трансмиссия": (14, 3),
    
    "Механический тормоз": (7, 1),
    "Гидравлический тормоз": (11, 1),
    "Shimano Deore": (11, -1),
    "Цепь": (14, 1)
}

# Рисуем вершины
nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=4000, edgecolors='black')
nx.draw_networkx_labels(G, pos, font_size=11, font_weight="bold")

# Рисуем стрелки
nx.draw_networkx_edges(G, pos, arrowstyle='-|>', arrowsize=25, edge_color='gray', width=2, node_size=4000)

# Подписи для связей
edge_labels = nx.get_edge_attributes(G, 'label')
nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_color='red', font_size=10, 
                             bbox=dict(facecolor='white', edgecolor='none', alpha=0.8))

plt.title("Онтология: Устройство и классификация велосипедов", fontsize=20)
plt.axis('off')
plt.tight_layout()

# Сохраняем картинку
plt.savefig("ontology.png", format="png", dpi=300)
plt.show()