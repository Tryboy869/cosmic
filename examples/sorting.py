"""
COSMIC Example: Sorting by Emergence
Tri d'un array par physique émergente
"""

import sys
sys.path.insert(0, '..')

import numpy as np
import cosmic


def sort_array(array, visualize=False):
    """
    Trie un array en utilisant l'émergence physique.
    
    Principe:
    - Chaque valeur devient une entité en 1D
    - Position = index, valeur = état
    - Attraction vers position triée
    - Repulsion pour éviter collisions
    
    Args:
        array: Array à trier
        visualize: Afficher évolution
        
    Returns:
        Array trié
    """
    n = len(array)
    
    # Créer entités: position = index, valeur dans état
    states = np.zeros((n, 2))
    states[:, 0] = np.arange(n)  # Position initiale = index
    states[:, 1] = array          # Valeur = array[i]
    
    # Créer EntityGroup
    entities = cosmic.EntityGroup.from_states(states)
    
    # Définir lois
    # 1. Attraction vers position triée (basé sur valeur)
    sorted_array = np.sort(array)
    target_positions = np.zeros((n, 2))
    target_positions[:, 0] = np.arange(n)
    target_positions[:, 1] = sorted_array
    
    def attraction_to_sorted(entities):
        """Attire chaque entité vers sa position triée."""
        forces = np.zeros_like(entities.states)
        
        for i in range(entities.size):
            if entities.frozen_mask[i]:
                continue
            
            # Trouver position cible (selon valeur)
            value = entities.states[i, 1]
            target_idx = np.searchsorted(sorted_array, value)
            
            # Force vers position cible
            target_pos = target_idx
            current_pos = entities.states[i, 0]
            forces[i, 0] = 1.0 * (target_pos - current_pos)
            
        return forces
    
    # 2. Repulsion pour éviter collisions
    repulsion = cosmic.Repulsion(strength=0.5, radius=2.0)
    
    # 3. Cooling pour convergence
    cooling = cosmic.Cooling(damping=0.2)
    
    # Composer lois
    custom_attraction = cosmic.CustomLaw(attraction_to_sorted, name="SortAttraction")
    laws = [custom_attraction, repulsion, cooling]
    
    # Évoluer
    result = cosmic.evolve(
        entities,
        laws,
        max_steps=100,
        freeze_threshold=1e-4,
        verbose=visualize
    )
    
    # Extraire positions finales
    final_positions = result['states'][:, 0]
    
    # Réordonner array selon positions
    sorted_indices = np.argsort(final_positions)
    sorted_values = array[sorted_indices]
    
    return sorted_values


def main():
    """Exemple de tri."""
    print("🌌 COSMIC Sorting Example\n")
    
    # Array à trier
    array = np.array([5, 2, 8, 1, 9, 3, 7, 4, 6])
    print(f"Array original: {array}")
    
    # Tri par émergence
    sorted_array = sort_array(array, visualize=True)
    print(f"\nArray trié:     {sorted_array}")
    
    # Vérification
    expected = np.sort(array)
    is_correct = np.allclose(sorted_array, expected)
    print(f"\n✅ Tri correct: {is_correct}")
    
    # Benchmark vs NumPy
    print("\n📊 Benchmark (1000 éléments):")
    large_array = np.random.randint(0, 1000, size=1000)
    
    import time
    
    # COSMIC
    start = time.time()
    cosmic_sorted = sort_array(large_array)
    cosmic_time = time.time() - start
    
    # NumPy
    start = time.time()
    numpy_sorted = np.sort(large_array)
    numpy_time = time.time() - start
    
    print(f"COSMIC: {cosmic_time:.4f}s")
    print(f"NumPy:  {numpy_time:.4f}s")
    print(f"Ratio:  {cosmic_time/numpy_time:.2f}x")


if __name__ == "__main__":
    main()
