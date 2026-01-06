"""
COSMIC Framework - Physical Laws
Lois physiques composables pour émergence
"""

import numpy as np
from abc import ABC, abstractmethod
from typing import Optional, Callable


class Law(ABC):
    """
    Loi physique abstraite.
    
    Toute loi doit implémenter compute() pour calculer les forces.
    Les lois sont composables via addition.
    """
    
    @abstractmethod
    def compute(self, entities) -> np.ndarray:
        """
        Calcule les forces pour chaque entité.
        
        Args:
            entities: EntityGroup
            
        Returns:
            Array (n_entities, n_dims) des forces
        """
        pass
    
    def __add__(self, other):
        """Permet composition: law1 + law2"""
        return CompositeLaw([self, other])
    
    def __repr__(self):
        return f"{self.__class__.__name__}()"


class Attraction(Law):
    """
    Loi d'attraction vers une cible ou un centre.
    
    Force = strength * (target - position)
    """
    
    def __init__(self, target: Optional[np.ndarray] = None, strength: float = 1.0):
        """
        Args:
            target: Position cible (None = centre de masse)
            strength: Intensité de l'attraction
        """
        self.target = target
        self.strength = strength
    
    def compute(self, entities) -> np.ndarray:
        """Calcule forces d'attraction."""
        # Déterminer cible
        if self.target is not None:
            target = np.array(self.target)
        else:
            # Centre de masse des entités actives
            active_mask = ~entities.frozen_mask
            if not np.any(active_mask):
                return np.zeros_like(entities.states)
            target = np.mean(entities.states[active_mask], axis=0)
        
        # Force = strength * (target - position)
        forces = self.strength * (target - entities.states)
        
        # Annuler forces sur entités frozen
        forces[entities.frozen_mask] = 0.0
        
        return forces
    
    def __repr__(self):
        return f"Attraction(target={self.target}, strength={self.strength})"


class Repulsion(Law):
    """
    Loi de répulsion pairwise entre entités.
    
    Force = strength * exp(-distance) * direction
    """
    
    def __init__(self, strength: float = 1.0, radius: float = 1.0):
        """
        Args:
            strength: Intensité de la répulsion
            radius: Rayon d'influence
        """
        self.strength = strength
        self.radius = radius
    
    def compute(self, entities) -> np.ndarray:
        """Calcule forces de répulsion pairwise."""
        forces = np.zeros_like(entities.states)
        active_mask = ~entities.frozen_mask
        active_indices = entities.get_active_indices()
        
        if len(active_indices) < 2:
            return forces
        
        # Calcul pairwise vectorisé
        for i in active_indices:
            # Vecteurs de i vers toutes les autres entités
            diff = entities.states - entities.states[i]
            
            # Distances
            distances = np.linalg.norm(diff, axis=1)
            distances[i] = np.inf  # Éviter auto-répulsion
            
            # Force exponentielle
            with np.errstate(divide='ignore', invalid='ignore'):
                force_magnitude = self.strength * np.exp(-distances / self.radius)
                force_magnitude[distances == 0] = 0
                
                # Direction (normalisée)
                directions = -diff / distances[:, np.newaxis]
                directions[~np.isfinite(directions)] = 0
                
                # Force totale sur i
                forces[i] = np.sum(force_magnitude[:, np.newaxis] * directions, axis=0)
        
        # Annuler forces sur entités frozen
        forces[entities.frozen_mask] = 0.0
        
        return forces
    
    def __repr__(self):
        return f"Repulsion(strength={self.strength}, radius={self.radius})"


class Cooling(Law):
    """
    Loi de refroidissement (friction).
    
    Force = -damping * velocity
    Permet convergence en dissipant énergie cinétique.
    """
    
    def __init__(self, damping: float = 0.1):
        """
        Args:
            damping: Coefficient de friction (0-1)
        """
        self.damping = damping
    
    def compute(self, entities) -> np.ndarray:
        """Calcule forces de friction."""
        # Force = -damping * velocity
        forces = -self.damping * entities.velocities
        
        # Annuler sur entités frozen
        forces[entities.frozen_mask] = 0.0
        
        return forces
    
    def __repr__(self):
        return f"Cooling(damping={self.damping})"


class Alignment(Law):
    """
    Loi d'alignement (comme dans boids/flocking).
    
    Force = strength * (moyenne_velocities - velocity_self)
    """
    
    def __init__(self, strength: float = 0.5, radius: Optional[float] = None):
        """
        Args:
            strength: Intensité de l'alignement
            radius: Rayon de voisinage (None = global)
        """
        self.strength = strength
        self.radius = radius
    
    def compute(self, entities) -> np.ndarray:
        """Calcule forces d'alignement."""
        forces = np.zeros_like(entities.velocities)
        active_mask = ~entities.frozen_mask
        active_indices = entities.get_active_indices()
        
        if len(active_indices) < 2:
            return forces
        
        if self.radius is None:
            # Alignement global
            mean_velocity = np.mean(entities.velocities[active_mask], axis=0)
            forces[active_mask] = self.strength * (mean_velocity - entities.velocities[active_mask])
        else:
            # Alignement local
            for i in active_indices:
                # Trouver voisins dans rayon
                diff = entities.states - entities.states[i]
                distances = np.linalg.norm(diff, axis=1)
                neighbors = (distances <= self.radius) & (distances > 0) & active_mask
                
                if np.any(neighbors):
                    mean_velocity = np.mean(entities.velocities[neighbors], axis=0)
                    forces[i] = self.strength * (mean_velocity - entities.velocities[i])
        
        # Annuler sur frozen
        forces[entities.frozen_mask] = 0.0
        
        return forces
    
    def __repr__(self):
        return f"Alignment(strength={self.strength}, radius={self.radius})"


class CustomLaw(Law):
    """
    Loi personnalisée définie par une fonction.
    
    Permet aux utilisateurs de créer leurs propres lois.
    """
    
    def __init__(self, func: Callable, name: str = "CustomLaw"):
        """
        Args:
            func: Fonction (entities) -> forces
            name: Nom de la loi
        """
        self.func = func
        self.name = name
    
    def compute(self, entities) -> np.ndarray:
        """Applique la fonction personnalisée."""
        forces = self.func(entities)
        
        # Annuler sur frozen
        forces[entities.frozen_mask] = 0.0
        
        return forces
    
    def __repr__(self):
        return f"{self.name}(custom)"


class CompositeLaw(Law):
    """
    Composition de plusieurs lois.
    
    Force totale = somme des forces de chaque loi.
    """
    
    def __init__(self, laws: list):
        """
        Args:
            laws: Liste de Law à composer
        """
        self.laws = laws
    
    def compute(self, entities) -> np.ndarray:
        """Calcule la somme des forces."""
        total_forces = np.zeros_like(entities.states)
        
        for law in self.laws:
            total_forces += law.compute(entities)
        
        return total_forces
    
    def __add__(self, other):
        """Permet addition continue: law1 + law2 + law3"""
        return CompositeLaw(self.laws + [other])
    
    def __repr__(self):
        return f"CompositeLaw({len(self.laws)} laws)"


class GoalLaw(Law):
    """
    Loi orientée objectif.
    
    Attire vers états minimisant une fonction objectif.
    """
    
    def __init__(self, goal_func: Callable, strength: float = 1.0, epsilon: float = 1e-3):
        """
        Args:
            goal_func: Fonction (states) -> scalar (à minimiser)
            strength: Intensité de l'attraction
            epsilon: Pas pour gradient numérique
        """
        self.goal_func = goal_func
        self.strength = strength
        self.epsilon = epsilon
    
    def compute(self, entities) -> np.ndarray:
        """Calcule gradient de la fonction objectif."""
        forces = np.zeros_like(entities.states)
        active_indices = entities.get_active_indices()
        
        for i in active_indices:
            # Gradient numérique
            gradient = np.zeros(entities.dims)
            
            for d in range(entities.dims):
                # Perturbation positive
                states_plus = entities.states.copy()
                states_plus[i, d] += self.epsilon
                value_plus = self.goal_func(states_plus)
                
                # Perturbation négative
                states_minus = entities.states.copy()
                states_minus[i, d] -= self.epsilon
                value_minus = self.goal_func(states_minus)
                
                # Gradient central
                gradient[d] = (value_plus - value_minus) / (2 * self.epsilon)
            
            # Force = -gradient (minimisation)
            forces[i] = -self.strength * gradient
        
        # Annuler sur frozen
        forces[entities.frozen_mask] = 0.0
        
        return forces
    
    def __repr__(self):
        return f"GoalLaw(strength={self.strength})"
