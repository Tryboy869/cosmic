"""
COSMIC Framework - Universal Evolution Engine
Fonction evolve() universelle pour tout système
"""

import numpy as np
from typing import Dict, Any, Optional, List, Callable, Union
from .core import EntityGroup, Orchestrator
from .laws import Law


def evolve(
    entities: Union[EntityGroup, np.ndarray, List],
    laws: Union[Law, List[Law]],
    max_steps: int = 100,
    freeze_threshold: float = 1e-6,
    dt: float = 0.01,
    goal: Optional[Callable] = None,
    engine: str = "numpy",
    verbose: bool = False
) -> Dict[str, Any]:
    """
    🌟 Fonction universelle d'évolution COSMIC.
    
    Fait évoluer un système d'entités sous l'influence de lois physiques
    jusqu'à convergence ou max_steps.
    
    Args:
        entities: EntityGroup, array NumPy ou liste d'états initiaux
        laws: Loi ou liste de lois à appliquer
        max_steps: Nombre maximum d'itérations
        freeze_threshold: Seuil d'énergie pour freeze automatique
        dt: Pas de temps d'intégration
        goal: Fonction objectif optionnelle (states) -> scalar
        engine: "numpy" ou "go" (auto-fallback si go absent)
        verbose: Afficher progression
        
    Returns:
        Dict contenant:
            - states: États finaux (n_entities, n_dims)
            - frozen_mask: Masque des entités convergées
            - history: Historique énergétique
            - converged: Bool de convergence complète
            - steps: Nombre d'étapes exécutées
    
    Examples:
        >>> # Cas simple
        >>> states = np.random.randn(100, 2)
        >>> result = evolve(states, Attraction())
        
        >>> # Avec composition de lois
        >>> laws = Attraction() + Repulsion(strength=0.5) + Cooling(0.1)
        >>> result = evolve(states, laws, max_steps=200)
        
        >>> # Avec objectif
        >>> def objective(states):
        ...     return np.sum(states**2)  # Minimiser distance à origine
        >>> result = evolve(states, [Cooling(0.1)], goal=objective)
    """
    
    # 1. Normaliser entities en EntityGroup
    if isinstance(entities, EntityGroup):
        group = entities
    elif isinstance(entities, np.ndarray):
        group = EntityGroup.from_states(entities)
    elif isinstance(entities, list):
        group = EntityGroup.from_states(np.array(entities))
    else:
        raise ValueError(f"entities doit être EntityGroup, array ou liste, pas {type(entities)}")
    
    # 2. Normaliser laws en liste
    if isinstance(laws, Law):
        laws_list = [laws]
    elif isinstance(laws, list):
        laws_list = laws
    else:
        raise ValueError(f"laws doit être Law ou liste de Laws, pas {type(laws)}")
    
    # 3. Ajouter GoalLaw si objectif fourni
    if goal is not None:
        from .laws import GoalLaw
        laws_list.append(GoalLaw(goal, strength=1.0))
    
    # 4. Choisir engine
    if engine == "go":
        try:
            result = _evolve_go(group, laws_list, max_steps, freeze_threshold, dt, verbose)
            return result
        except Exception as e:
            if verbose:
                print(f"⚠️ Go engine failed: {e}, fallback to NumPy")
            engine = "numpy"
    
    # 5. Engine NumPy (toujours disponible)
    if engine == "numpy":
        result = _evolve_numpy(group, laws_list, max_steps, freeze_threshold, dt, verbose)
        return result
    
    raise ValueError(f"Engine inconnu: {engine}")


def _evolve_numpy(
    entities: EntityGroup,
    laws: List[Law],
    max_steps: int,
    freeze_threshold: float,
    dt: float,
    verbose: bool
) -> Dict[str, Any]:
    """
    Évolution avec moteur NumPy.
    
    Exécution vectorisée haute performance.
    """
    
    # Créer orchestrateur
    orchestrator = Orchestrator(entities)
    
    # Ajouter lois
    for law in laws:
        orchestrator.add_law(law)
    
    # Évolution
    if verbose:
        print(f"🚀 NumPy Engine: {entities.size} entités, {len(laws)} lois")
    
    steps_executed = 0
    for step in range(max_steps):
        steps_executed = step + 1
        
        # Étape
        orchestrator.step(dt)
        
        # Check freezing
        newly_frozen = entities.check_freezing(freeze_threshold)
        
        if verbose and step % 10 == 0:
            active = np.sum(~entities.frozen_mask)
            energy = entities.kinetic_energy()
            print(f"  Step {step}: active={active}, energy={energy:.6f}, frozen={newly_frozen}")
        
        # Convergence complète?
        if np.all(entities.frozen_mask):
            if verbose:
                print(f"✅ Convergence à step {step}")
            break
    
    return {
        'states': entities.states.copy(),
        'frozen_mask': entities.frozen_mask.copy(),
        'history': entities.history,
        'converged': np.all(entities.frozen_mask),
        'steps': steps_executed,
        'engine': 'numpy'
    }


def _evolve_go(
    entities: EntityGroup,
    laws: List[Law],
    max_steps: int,
    freeze_threshold: float,
    dt: float,
    verbose: bool
) -> Dict[str, Any]:
    """
    Évolution avec moteur Go.
    
    Délègue calcul au backend Go pour haute performance.
    """
    try:
        from .router import GoRouter
        
        if verbose:
            print(f"🚀 Go Engine: {entities.size} entités, {len(laws)} lois")
        
        # Créer router
        router = GoRouter()
        
        # Exécuter
        result = router.execute(
            entities=entities,
            laws=laws,
            max_steps=max_steps,
            freeze_threshold=freeze_threshold,
            dt=dt
        )
        
        result['engine'] = 'go'
        return result
        
    except ImportError as e:
        raise RuntimeError(f"Module router.py non trouvé: {e}")
    except Exception as e:
        raise RuntimeError(f"Erreur Go engine: {e}")


# Aliases pratiques
run = evolve
simulate = evolve


def quick_solve(
    initial_states: np.ndarray,
    law_type: str = "attraction",
    **kwargs
) -> np.ndarray:
    """
    Résolution rapide avec loi prédéfinie.
    
    Args:
        initial_states: États initiaux
        law_type: "attraction", "repulsion", "cooling"
        **kwargs: Paramètres pour evolve()
        
    Returns:
        États finaux
    
    Example:
        >>> states = np.random.randn(50, 2)
        >>> final = quick_solve(states, "attraction")
    """
    from .laws import Attraction, Repulsion, Cooling
    
    law_map = {
        "attraction": Attraction(),
        "repulsion": Repulsion(),
        "cooling": Cooling(),
        "all": Attraction() + Repulsion(strength=0.3) + Cooling(0.1)
    }
    
    if law_type not in law_map:
        raise ValueError(f"law_type doit être: {list(law_map.keys())}")
    
    law = law_map[law_type]
    result = evolve(initial_states, law, **kwargs)
    
    return result['states']


def measure_convergence(history: Dict[str, List]) -> Dict[str, float]:
    """
    Mesure métriques de convergence depuis historique.
    
    Args:
        history: Historique retourné par evolve()
        
    Returns:
        Métriques: convergence_rate, final_energy, etc.
    """
    energy = np.array(history['energy'])
    active = np.array(history['active_count'])
    
    # Taux de convergence
    if len(energy) > 1:
        convergence_rate = (energy[0] - energy[-1]) / len(energy)
    else:
        convergence_rate = 0.0
    
    # Énergie finale
    final_energy = energy[-1] if len(energy) > 0 else 0.0
    
    # Temps de demi-vie (50% entités frozen)
    half_life = -1
    target = active[0] / 2
    for i, a in enumerate(active):
        if a <= target:
            half_life = i
            break
    
    return {
        'convergence_rate': convergence_rate,
        'final_energy': final_energy,
        'half_life': half_life,
        'total_steps': len(energy)
    }
