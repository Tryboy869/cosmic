"""
COSMIC Framework - Core Primitives
Entités, Groupes et Gestion d'État
"""

import numpy as np
from typing import Dict, Any, Optional, List


class Entity:
    """
    Entité fondamentale du système COSMIC.
    
    Une entité possède:
    - state: position dans l'espace
    - velocity: vitesse de déplacement
    - frozen: état de convergence
    - params: paramètres personnalisés
    """
    
    def __init__(self, state: np.ndarray, params: Optional[Dict[str, Any]] = None):
        """
        Initialise une entité.
        
        Args:
            state: Position/état initial (array NumPy)
            params: Paramètres optionnels (masse, charge, etc.)
        """
        self.state = np.array(state, dtype=np.float64)
        self.velocity = np.zeros_like(self.state)
        self.frozen = False
        self.params = params or {}
    
    def __repr__(self):
        return f"Entity(state={self.state}, frozen={self.frozen})"


class EntityGroup:
    """
    Collection vectorisée d'entités pour calculs haute performance.
    
    Stockage optimisé:
    - states: matrice (n_entities, n_dims)
    - velocities: matrice (n_entities, n_dims)
    - frozen_mask: vecteur booléen (n_entities,)
    """
    
    def __init__(self, size: int, dims: int, params: Optional[Dict[str, Any]] = None):
        """
        Initialise un groupe d'entités.
        
        Args:
            size: Nombre d'entités
            dims: Dimensions de l'espace d'état
            params: Paramètres partagés
        """
        self.size = size
        self.dims = dims
        self.params = params or {}
        
        # Stockage vectorisé
        self.states = np.random.randn(size, dims).astype(np.float64)
        self.velocities = np.zeros((size, dims), dtype=np.float64)
        self.frozen_mask = np.zeros(size, dtype=bool)
        
        # Historique
        self.history = {
            'energy': [],
            'frozen_count': [],
            'active_count': []
        }
    
    @classmethod
    def from_states(cls, states: np.ndarray, params: Optional[Dict[str, Any]] = None):
        """
        Crée un groupe depuis un array d'états.
        
        Args:
            states: Array (n, dims) des états initiaux
            params: Paramètres optionnels
        """
        states = np.array(states, dtype=np.float64)
        size, dims = states.shape
        
        group = cls(size, dims, params)
        group.states = states
        return group
    
    def get_active_indices(self) -> np.ndarray:
        """Retourne les indices des entités actives (non-frozen)."""
        return np.where(~self.frozen_mask)[0]
    
    def get_frozen_indices(self) -> np.ndarray:
        """Retourne les indices des entités frozen."""
        return np.where(self.frozen_mask)[0]
    
    def freeze_entity(self, index: int):
        """
        Freeze une entité spécifique.
        
        Args:
            index: Index de l'entité à freeze
        """
        self.frozen_mask[index] = True
        self.velocities[index] = 0.0
    
    def unfreeze_entity(self, index: int):
        """
        Unfreeze une entité spécifique.
        
        Args:
            index: Index de l'entité à unfreeze
        """
        self.frozen_mask[index] = False
    
    def freeze_all(self):
        """Freeze toutes les entités."""
        self.frozen_mask[:] = True
        self.velocities[:] = 0.0
    
    def unfreeze_all(self):
        """Unfreeze toutes les entités."""
        self.frozen_mask[:] = False
    
    def unfreeze_radius(self, center_idx: int, radius: float):
        """
        Unfreeze les entités dans un rayon autour d'un centre.
        
        Args:
            center_idx: Index de l'entité centrale
            radius: Rayon de dégel
        """
        center = self.states[center_idx]
        distances = np.linalg.norm(self.states - center, axis=1)
        mask = distances <= radius
        self.frozen_mask[mask] = False
    
    def kinetic_energy(self) -> float:
        """Calcule l'énergie cinétique totale du système."""
        # Énergie = 0.5 * sum(v²) pour entités actives
        active_velocities = self.velocities[~self.frozen_mask]
        if len(active_velocities) == 0:
            return 0.0
        return 0.5 * np.sum(active_velocities ** 2)
    
    def apply_forces(self, forces: np.ndarray, dt: float = 0.01):
        """
        Applique des forces aux entités actives.
        
        Args:
            forces: Array (n_entities, n_dims) de forces
            dt: Pas de temps
        """
        # Intégration d'Euler sur entités actives
        active_mask = ~self.frozen_mask
        
        # F = ma, donc a = F (mass = 1)
        self.velocities[active_mask] += forces[active_mask] * dt
        self.states[active_mask] += self.velocities[active_mask] * dt
    
    def check_freezing(self, threshold: float = 1e-6) -> int:
        """
        Détecte et freeze les entités convergées.
        
        Args:
            threshold: Seuil d'énergie cinétique pour freeze
            
        Returns:
            Nombre d'entités nouvellement frozen
        """
        active_mask = ~self.frozen_mask
        velocities_norm = np.linalg.norm(self.velocities[active_mask], axis=1)
        
        # Freeze si énergie cinétique < threshold
        low_energy_mask = velocities_norm < threshold
        
        # Compter nouvelles entités frozen
        newly_frozen = np.sum(low_energy_mask)
        
        # Appliquer freeze
        active_indices = self.get_active_indices()
        freeze_indices = active_indices[low_energy_mask]
        self.frozen_mask[freeze_indices] = True
        self.velocities[freeze_indices] = 0.0
        
        return newly_frozen
    
    def update_history(self):
        """Met à jour l'historique du système."""
        self.history['energy'].append(self.kinetic_energy())
        self.history['frozen_count'].append(np.sum(self.frozen_mask))
        self.history['active_count'].append(np.sum(~self.frozen_mask))
    
    def __repr__(self):
        active = np.sum(~self.frozen_mask)
        frozen = np.sum(self.frozen_mask)
        return f"EntityGroup(size={self.size}, dims={self.dims}, active={active}, frozen={frozen})"


class Orchestrator:
    """
    Orchestrateur principal - Interface haut niveau.
    
    Gère l'évolution du système avec lois physiques.
    """
    
    def __init__(self, entities: EntityGroup):
        """
        Initialise l'orchestrateur.
        
        Args:
            entities: Groupe d'entités à orchestrer
        """
        self.entities = entities
        self.laws = []
    
    def add_law(self, law):
        """
        Ajoute une loi physique au système.
        
        Args:
            law: Instance de Law à appliquer
        """
        self.laws.append(law)
    
    def compute_forces(self) -> np.ndarray:
        """
        Calcule les forces totales en combinant toutes les lois.
        
        Returns:
            Array (n_entities, n_dims) des forces totales
        """
        total_forces = np.zeros_like(self.entities.states).astype(np.float64)
        
        for law in self.laws:
            forces = law.compute(self.entities)
            total_forces += forces
        
        return total_forces
    
    def step(self, dt: float = 0.01):
        """
        Exécute un pas de temps.
        
        Args:
            dt: Pas de temps
        """
        # 1. Calculer forces
        forces = self.compute_forces()
        
        # 2. Appliquer forces
        self.entities.apply_forces(forces, dt)
        
        # 3. Mettre à jour historique
        self.entities.update_history()
    
    def run(self, max_steps: int = 100, freeze_threshold: float = 1e-6) -> Dict[str, Any]:
        """
        Exécute l'évolution complète.
        
        Args:
            max_steps: Nombre max d'itérations
            freeze_threshold: Seuil pour freeze automatique
            
        Returns:
            Résultats avec états finaux et historique
        """
        for step in range(max_steps):
            # Étape d'évolution
            self.step()
            
            # Check freezing
            newly_frozen = self.entities.check_freezing(freeze_threshold)
            
            # Convergence complète?
            if np.all(self.entities.frozen_mask):
                print(f"✅ Convergence complète à step {step}")
                break
        
        return {
            'states': self.entities.states.copy(),
            'frozen_mask': self.entities.frozen_mask.copy(),
            'history': self.entities.history,
            'converged': np.all(self.entities.frozen_mask)
        }
    
    def __repr__(self):
        return f"Orchestrator(entities={self.entities}, laws={len(self.laws)})"
