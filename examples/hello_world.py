"""
COSMIC Hello World
Premier exemple minimaliste
"""

import sys
sys.path.insert(0, '..')

import numpy as np
import cosmic


def main():
    print("🌌 COSMIC Hello World\n")
    
    # Créer 10 entités aléatoires en 2D
    states = np.random.randn(10, 2) * 5
    print(f"États initiaux:\n{states}\n")
    
    # Loi simple: Attraction vers origine + Cooling
    laws = cosmic.Attraction(target=[0, 0]) + cosmic.Cooling(0.1)
    
    # Évoluer
    result = cosmic.evolve(states, laws, max_steps=50, verbose=True)
    
    print(f"\nÉtats finaux:\n{result['states']}")
    print(f"\nConvergence: {result['converged']}")
    print(f"Étapes: {result['steps']}")
    
    # Vérifier convergence vers origine
    final_distances = np.linalg.norm(result['states'], axis=1)
    print(f"\nDistances finales à l'origine:")
    print(f"  Moyenne: {np.mean(final_distances):.6f}")
    print(f"  Max: {np.max(final_distances):.6f}")


if __name__ == "__main__":
    main()
