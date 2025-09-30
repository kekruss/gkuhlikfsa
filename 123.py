import heapq
from typing import Dict, List, Tuple, Optional, Union

class TransportGraph:
    def __init__(self):
        self.stations = {}
        self.graph = {}
        self.station_index = {}
        self.index_station = {}
    
    def add_station(self, name: str):
        if name not in self.graph:
            self.graph[name] = []
            self.stations[name] = name
    
    def add_route(self, from_station: str, to_station: str, weight: float):
        self.add_station(from_station)
        self.add_station(to_station)
        self.graph[from_station].append((to_station, weight))
        self.graph[to_station].append((from_station, weight))
    
    def _initialize_indexes(self):
        self.station_index = {station: idx for idx, station in enumerate(self.graph.keys())}
        self.index_station = {idx: station for station, idx in self.station_index.items()}
    
    def shortest_path_Dijkstra(self, start: str) -> Dict[str, float]:
        if start not in self.graph:
            return {}
        
        distances = {station: float('inf') for station in self.graph}
        distances[start] = 0
        pq = [(0, start)]
        
        while pq:
            current_dist, current_station = heapq.heappop(pq)
            
            if current_dist > distances[current_station]:
                continue
            
            for neighbor, weight in self.graph[current_station]:
                distance = current_dist + weight
                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    heapq.heappush(pq, (distance, neighbor))
        
        return distances
    
    def shortest_path_BellmanFord(self, start: str) -> Dict[str, float]:
        if start not in self.graph:
            return {}
        
        distances = {station: float('inf') for station in self.graph}
        distances[start] = 0
        
        for _ in range(len(self.graph) - 1):
            updated = False
            for station in self.graph:
                if distances[station] == float('inf'):
                    continue
                for neighbor, weight in self.graph[station]:
                    if distances[station] + weight < distances[neighbor]:
                        distances[neighbor] = distances[station] + weight
                        updated = True
            if not updated:
                break
        
        for station in self.graph:
            if distances[station] == float('inf'):
                continue
            for neighbor, weight in self.graph[station]:
                if distances[station] + weight < distances[neighbor]:
                    raise ValueError("Обнаружен цикл отрицательного веса")
        
        return distances
    
    def all_pairs_shortest_paths_FloydWarshall(self) -> List[List[float]]:
        self._initialize_indexes()
        n = len(self.graph)
        
        dist = [[float('inf')] * n for _ in range(n)]
        
        for i in range(n):
            dist[i][i] = 0
        
        for station in self.graph:
            i = self.station_index[station]
            for neighbor, weight in self.graph[station]:
                j = self.station_index[neighbor]
                dist[i][j] = weight
        
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if dist[i][j] > dist[i][k] + dist[k][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
        
        return dist

class NetworkOptimizer:
    def __init__(self, graph: TransportGraph):
        self.graph = graph
    
    def minimum_spanning_tree_Kruskal(self) -> List[Tuple[str, str, float]]:
        edges = []
        for station in self.graph.graph:
            for neighbor, weight in self.graph.graph[station]:
                if station < neighbor:
                    edges.append((weight, station, neighbor))
        
        edges.sort()
        
        parent = {station: station for station in self.graph.graph}
        
        def find(station):
            if parent[station] != station:
                parent[station] = find(parent[station])
            return parent[station]
        
        def union(station1, station2):
            root1 = find(station1)
            root2 = find(station2)
            if root1 != root2:
                parent[root2] = root1
                return True
            return False
        
        mst = []
        total_weight = 0
        
        for weight, station1, station2 in edges:
            if union(station1, station2):
                mst.append((station1, station2, weight))
                total_weight += weight
        
        return mst, total_weight
    
    def minimum_spanning_tree_Prim(self) -> List[Tuple[str, str, float]]:
        if not self.graph.graph:
            return [], 0
        
        start_station = next(iter(self.graph.graph))
        visited = {start_station}
        edges = []
        total_weight = 0
        
        available_edges = [
            (weight, start_station, neighbor) 
            for neighbor, weight in self.graph.graph[start_station]
        ]
        heapq.heapify(available_edges)
        
        while available_edges and len(visited) < len(self.graph.graph):
            weight, from_station, to_station = heapq.heappop(available_edges)
            
            if to_station in visited:
                continue
            
            visited.add(to_station)
            edges.append((from_station, to_station, weight))
            total_weight += weight
            
            for neighbor, new_weight in self.graph.graph[to_station]:
                if neighbor not in visited:
                    heapq.heappush(available_edges, (new_weight, to_station, neighbor))
        
        return edges, total_weight

def create_city_network() -> TransportGraph:
    graph = TransportGraph()
    
    stations = [
        "Центр. вокзал", "Пл. Ленина", "Автостанция-1", "Университет",
        "Вокзал-Северный", "Автостанция-2", "Парковая", "Портовая"
    ]
    
    routes = [
        ("Центр. вокзал", "Пл. Ленина", 1.2),
        ("Центр. вокзал", "Автостанция-1", 3.5),
        ("Центр. вокзал", "Вокзал-Северный", 4.0),
        ("Пл. Ленина", "Автостанция-1", 2.1),
        ("Пл. Ленина", "Университет", 0.8),
        ("Пл. Ленина", "Автостанция-2", 3.0),
        ("Пл. Ленина", "Парковая", 1.5),
        ("Автостанция-1", "Автостанция-2", 5.4),
        ("Автостанция-1", "Портовая", 4.2),
        ("Университет", "Вокзал-Северный", 2.7),
        ("Университет", "Автостанция-2", 1.9),
        ("Вокзал-Северный", "Парковая", 3.3),
        ("Вокзал-Северный", "Портовая", 6.0),
        ("Автостанция-2", "Парковая", 2.5)
    ]
    
    for station in stations:
        graph.add_station(station)
    
    for from_station, to_station, weight in routes:
        graph.add_route(from_station, to_station, weight)
    
    return graph

def main():
    city_graph = create_city_network()
    optimizer = NetworkOptimizer(city_graph)
    
    print("=== АНАЛИЗ ГОРОДСКОЙ ТРАНСПОРТНОЙ СЕТИ ===\n")
    
    print("1. КРАТЧАЙШИЕ ПУТИ ОТ ЦЕНТРАЛЬНОГО ВОКЗАЛА (Дейкстра):")
    dijkstra_result = city_graph.shortest_path_Dijkstra("Центр. вокзал")
    for station, distance in dijkstra_result.items():
        print(f"   {station}: {distance:.1f} км")
    
    print("\n2. ПРОВЕРКА ОТРИЦАТЕЛЬНЫХ ЦИКЛОВ (Беллман-Форд):")
    try:
        bellman_result = city_graph.shortest_path_BellmanFord("Центр. вокзал")
        print("   Отрицательных циклов не обнаружено")
    except ValueError as e:
        print(f"   Ошибка: {e}")
    
    print("\n3. МИНИМАЛЬНАЯ СЕТЬ ПУТЕЙ (Крускал):")
    mst_kruskal, total_kruskal = optimizer.minimum_spanning_tree_Kruskal()
    print("   Рёбра минимального остовного дерева:")
    for from_station, to_station, weight in mst_kruskal:
        print(f"   {from_station} ↔ {to_station}: {weight} км")
    print(f"   Суммарный вес: {total_kruskal:.1f} км")
    
    print("\n4. МИНИМАЛЬНАЯ СЕТЬ ПУТЕЙ (Прим):")
    mst_prim, total_prim = optimizer.minimum_spanning_tree_Prim()
    print("   Рёбра минимального остовного дерева:")
    for from_station, to_station, weight in mst_prim:
        print(f"   {from_station} ↔ {to_station}: {weight} км")
    print(f"   Суммарный вес: {total_prim:.1f} км")
    
    print("\n5. МАТРИЦА КРАТЧАЙШИХ РАССТОЯНИЙ МЕЖДУ ВСЕМИ СТАНЦИЯМИ (Флойд-Уоршелл):")
    floyd_matrix = city_graph.all_pairs_shortest_paths_FloydWarshall()
    stations_list = list(city_graph.graph.keys())
    
    print("   " + "".join(f"{s[:8]:>10}" for s in stations_list))
    for i, row in enumerate(floyd_matrix):
        print(f"{stations_list[i][:8]:>10}", end="")
        for dist in row:
            if dist == float('inf'):
                print(f"{'-':>10}", end="")
            else:
                print(f"{dist:>10.1f}", end="")
        print()

if __name__ == "__main__":
    main()