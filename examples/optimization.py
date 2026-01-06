"""
COSMIC Example: Optimization by Emergence
Minimisation de fonction par émergence
"""

import sys
sys.path.insert(0, '..')

import numpy as np
import cosmic


def minimize(func, bounds, n_particles=50, visualize=False):
    """
    Minimise une fonction avec émergence (Particle Swarm style).
    
    Args:
        func: Fonction à minimiser (array) -> scalar
        bounds: [(min, max), ...] pour chaque dimension
        n_particles: Nombre de particules
        visualize: Afficher évolution
        
    Returns:
        best_position: Position du minimum trouvé
        best_value: Valeur minimale trouvée
    """
    dims = len(bounds)
    
    # Initialiser particules aléatoirement
    states = np.random.uniform(
        low=[b[0] for b in bounds],
        high=[b[1] for b in bounds],
        size=(n_particles, dims)
    )
    
    # Créer EntityGroup
    entities = cosmic.EntityGroup.from_states(states)
    
    # Lois d'optimisation
    # 1. GoalLaw: gradient vers minimum
    goal_law = cosmic.GoalLaw(func, strength=1.0, epsilon=0.01)
    
    # 2. Attraction vers meilleur global
    def attraction_to_best(entities):
        """Attire vers meilleure position trouvée."""
        forces = np.zeros_like(entities.states)
        
        # Trouver meilleure position
        values = np.array([func(entities.states[i]) for i in range(entities.size)])
        best_idx = np.argmin(values)
        best_pos = entities.states[best_idx]
        
        # Force vers meilleur
        for i in range(entities.size):
            if entities.frozen_mask[i]:
                continue
            forces[i] = 0.3 * (best_pos - entities.states[i])
        
        return forces
    
    # 3. Repulsion légère (exploration)
    repulsion = cosmic.Repulsion(strength=0.1, radius=1.0)
    
    # 4. Cooling
    cooling = cosmic.Cooling(damping=0.2)
    
    # Composer lois
    attraction = cosmic.CustomLaw(attraction_to_best, name="BestAttraction")
    laws = [goal_law, attraction, repulsion, cooling]
    
    # Évoluer
    result = cosmic.evolve(
        entities,
        laws,
        max_steps=100,
        freeze_threshold=1e-4,
        verbose=visualize
    )
    
    # Trouver meilleure position
    final_states = result['states']
    values = np.array([func(final_states[i]) for i in range(n_particles)])
    best_idx = np.argmin(values)
    
    best_position = final_states[best_idx]
    best_value = values[best_idx]
    
    return best_position, best_value


def rastrigin(x):
    """
    Fonction de Rastrigin (difficile à optimiser).
    
    Global minimum: f(0, 0, ..., 0) = 0
    """
    n = len(x)
    A = 10
    return A * n + np.sum(x**2 - A * np.cos(2 * np.pi * x))


def sphere(x):
    """
    Fonction sphère (simple).
    
    Global minimum: f(0, 0, ..., 0) = 0
    """
    return np.sum(x**2)


def rosenbrock(x):
    """
    Fonction de Rosenbrock (vallée étroite).
    
    Global minimum: f(1, 1, ..., 1) = 0
    """
    return np.sum(100 * (x[1:] - x[:-1]**2)**2 + (1 - x[:-1])**2)


def main():
    """Exemples d'optimisation."""
    print("🌌 COSMIC Optimization Examples\n")
    
    # 1. Fonction sphère (facile)
    print("1️⃣ Sphere Function (2D)")
    print("   Global minimum: f(0, 0) = 0")
    
    best_pos, best_val = minimize(
        sphere,
        bounds=[(-5, 5), (-5, 5)],
        n_particles=30,
        visualize=True
    )
    
    print(f"   COSMIC found: f({best_pos[0]:.4f}, {best_pos[1]:.4f}) = {best_val:.6f}")
    print()
    
    # 2. Rastrigin (difficile)
    print("2️⃣ Rastrigin Function (2D)")
    print("   Global minimum: f(0, 0) = 0")
    
    best_pos, best_val = minimize(
        rastrigin,
        bounds=[(-5.12, 5.12), (-5.12, 5.12)],
        n_particles=50,
        visualize=True
    )
    
    print(f"   COSMIC found: f({best_pos[0]:.4f}, {best_pos[1]:.4f}) = {best_val:.6f}")
    print()
    
    # 3. Rosenbrock (vallée étroite)
    print("3️⃣ Rosenbrock Function (2D)")
    print("   Global minimum: f(1, 1) = 0")
    
    best_pos, best_val = minimize(
        rosenbrock,
        bounds=[(-2, 2), (-2, 2)],
        n_particles=40,
        visualize=True
    )
    
    print(f"   COSMIC found: f({best_pos[0]:.4f}, {best_pos[1]:.4f}) = {best_val:.6f}")
    print()
    
    # 4. Haute dimension
    print("4️⃣ Sphere Function (10D)")
    print("   Global minimum: f(0, ..., 0) = 0")
    
    def sphere_10d(x):
        return sphere(x)
    
    best_pos, best_val = minimize(
        sphere_10d,
        bounds=[(-5, 5)] * 10,
        n_particles=100,
        visualize=False
    )
    
    print(f"   COSMIC found: f({best_pos[:3]}, ...) = {best_val:.6f}")
    print()
    
    print("✅ Optimisation complète!")


if __name__ == "__main__":
    main()
