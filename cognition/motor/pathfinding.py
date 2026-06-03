# cognition/motor/pathfinding.py
import heapq
import numpy as np
from core.config import Config
from core.constants import ObjectType

class Node:
    """Nodo para el algoritmo A*"""
    def __init__(self, x, y, cost, parent=None):
        self.x = x
        self.y = y
        self.g = cost
        self.h = 0
        self.f = 0
        self.parent = parent
        
    def __lt__(self, other):
        return self.f < other.f

class Pathfinder:
    """Motor de busqueda de rutas espaciales usando A*"""
    def __init__(self, world, grid_size=None):
        self.world = world
        self.grid_size = grid_size or Config.GRID_SIZE
        
        self.cols = int(world.width // self.grid_size) + 1
        self.rows = int(world.height // self.grid_size) + 1

    def _is_walkable(self, cx, cy):
        """Verifica si la celda especifica es transitable (no hay obstaculos)."""
        if cx < 0 or cx >= self.cols or cy < 0 or cy >= self.rows:
            return False
            
        real_x = cx * self.grid_size + self.grid_size / 2
        real_y = cy * self.grid_size + self.grid_size / 2
        
        # Buscar objetos en esa area fisica
        nearby = self.world.get_nearby_objects((real_x, real_y), radius=self.grid_size)
        
        for obj in nearby:
            # Los obstaculos duros bloquean la celda
            if obj.type in (ObjectType.ROCK, ObjectType.TREE):
                return False
            # El fuego tambien es intransitable por seguridad
            if obj.type == ObjectType.FIRE:
                return False
                
        return True

    def find_path(self, start_pos, target_pos):
        """
        Encuentra una ruta desde start_pos hasta target_pos.
        Devuelve una lista de tuplas (x, y) de coordenadas reales.
        """
        start_x, start_y = start_pos
        target_x, target_y = target_pos
        
        start_cx = int(start_x // self.grid_size)
        start_cy = int(start_y // self.grid_size)
        target_cx = int(target_x // self.grid_size)
        target_cy = int(target_y // self.grid_size)
        
        # Si ya estamos en la celda destino o al lado, el path es directo
        if start_cx == target_cx and start_cy == target_cy:
            return [target_pos]
            
        open_list = []
        closed_set = set()
        
        start_node = Node(start_cx, start_cy, 0)
        start_node.h = abs(start_cx - target_cx) + abs(start_cy - target_cy)
        start_node.f = start_node.g + start_node.h
        
        heapq.heappush(open_list, start_node)
        
        max_iterations = 500  # Evitar bloqueos infinitos de CPU si no hay ruta
        iterations = 0
        
        # Neighbors: 8 direcciones (ortogonales y diagonales)
        neighbors = [
            (0, -1), (0, 1), (-1, 0), (1, 0),
            (-1, -1), (-1, 1), (1, -1), (1, 1)
        ]
        
        while open_list and iterations < max_iterations:
            iterations += 1
            current_node = heapq.heappop(open_list)
            
            # Llegamos a la meta
            if current_node.x == target_cx and current_node.y == target_cy:
                return self._reconstruct_path(current_node, target_pos)
                
            closed_set.add((current_node.x, current_node.y))
            
            for dx, dy in neighbors:
                nx, ny = current_node.x + dx, current_node.y + dy
                
                # Ignorar si ya se evaluo o si es un muro/roca
                if (nx, ny) in closed_set or not self._is_walkable(nx, ny):
                    continue
                    
                move_cost = 1.414 if dx != 0 and dy != 0 else 1.0
                new_g = current_node.g + move_cost
                
                # Si llegamos a una celda ya descubierta pero con mejor ruta, la actualizamos
                in_open = False
                for node in open_list:
                    if node.x == nx and node.y == ny:
                        in_open = True
                        if new_g < node.g:
                            node.g = new_g
                            node.f = node.g + node.h
                            node.parent = current_node
                            heapq.heapify(open_list)
                        break
                        
                # Si es celda nueva, la metemos a la lista abierta
                if not in_open:
                    new_node = Node(nx, ny, new_g, current_node)
                    new_node.h = abs(nx - target_cx) + abs(ny - target_cy)
                    new_node.f = new_node.g + new_node.h
                    heapq.heappush(open_list, new_node)
                    
        # Si no hay ruta posible hacia el objetivo, devolvemos el camino directo (podria atascarse)
        # Opcionalmente se puede devolver una ruta parcial hacia el nodo mas cercano.
        return [target_pos]

    def _reconstruct_path(self, end_node, exact_target_pos):
        """Reconstruye la lista de coordenadas y reemplaza el nodo final por la meta exacta."""
        path = []
        curr = end_node
        
        while curr is not None:
            # Convertir coordenadas del Grid a Píxeles reales
            real_x = curr.x * self.grid_size + self.grid_size / 2
            real_y = curr.y * self.grid_size + self.grid_size / 2
            path.append((real_x, real_y))
            curr = curr.parent
            
        path.reverse()
        
        # El ultimo paso en vez de ir al centro de la celda, debe ir a la coordenada exacta real de la manzana/agente
        if path:
            path[-1] = exact_target_pos
            
        return path
