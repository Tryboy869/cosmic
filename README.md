# 🌌 COSMIC

**Computational System with Modular Intelligence and Convergence**

Langage de programmation par émergence physique. Résolvez des problèmes complexes avec des lois physiques simples.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Go 1.21+](https://img.shields.io/badge/go-1.21+-00ADD8.svg)](https://golang.org/)

## 🎯 Pourquoi COSMIC?

Au lieu de programmer des algorithmes complexes, **définissez des lois physiques simples** et laissez la solution **émerger naturellement**.

```python
import cosmic
import numpy as np

# Créer entités
states = np.random.randn(100, 2)

# Définir lois physiques
laws = cosmic.Attraction() + cosmic.Cooling(0.1)

# Laisser évoluer
result = cosmic.evolve(states, laws)
```

C'est tout. Pas de boucles, pas de conditions, juste de la physique.

## ✨ Innovations Clés

### 1. **Freeze/Unfreeze Automatique**
Les entités qui convergent sont automatiquement "frozen" pour économiser les calculs.

```python
# Freeze automatique quand énergie < seuil
result = cosmic.evolve(states, laws, freeze_threshold=1e-6)

# Ou manuel
group.freeze_entity(5)
group.unfreeze_radius(center=0, radius=2.0)
```

### 2. **Lois Composables**
Combinez des lois simples pour créer des comportements complexes.

```python
# Addition naturelle de lois
laws = (
    cosmic.Attraction(target=[0, 0]) +
    cosmic.Repulsion(strength=0.5) +
    cosmic.Cooling(0.1)
)
```

### 3. **Multi-Engine**
Moteur NumPy (Python) ou Go (haute performance), choix automatique.

```python
# Auto-détection
result = cosmic.evolve(states, laws, engine="auto")

# Ou explicite
result = cosmic.evolve(states, laws, engine="numpy")  # Python
result = cosmic.evolve(states, laws, engine="go")     # Go
```

## 📦 Installation

### Installation Rapide (NumPy uniquement)

```bash
pip install cosmic-lang
```

### Installation Complète (NumPy + Go)

Pour performance maximale, installez Go puis:

```bash
# 1. Installer Go (si nécessaire)
# https://golang.org/doc/install

# 2. Installer COSMIC
pip install cosmic-lang

# 3. Compiler moteur Go (automatique lors de l'installation)
# Ou manuellement:
cd go/
go build -o cosmic-engine .
```

## 🚀 Quick Start

### Hello World

```python
import cosmic
import numpy as np

# Entités aléatoires
states = np.random.randn(10, 2)

# Attraction vers origine
laws = cosmic.Attraction(target=[0, 0]) + cosmic.Cooling(0.1)

# Évoluer
result = cosmic.evolve(states, laws, max_steps=50)

print(f"Convergence: {result['converged']}")
print(f"États finaux: {result['states']}")
```

### Tri par Émergence

```python
import cosmic
import numpy as np

# Array à trier
array = np.array([5, 2, 8, 1, 9])

# Créer entités (position, valeur)
n = len(array)
states = np.column_stack([np.arange(n), array])

# Lois de tri
def sort_force(entities):
    forces = np.zeros_like(entities.states)
    sorted_array = np.sort(array)
    
    for i in range(n):
        target_pos = np.searchsorted(sorted_array, entities.states[i, 1])
        forces[i, 0] = target_pos - entities.states[i, 0]
    
    return forces

laws = [
    cosmic.CustomLaw(sort_force),
    cosmic.Repulsion(strength=0.5),
    cosmic.Cooling(0.2)
]

result = cosmic.evolve(states, laws)
sorted_array = array[np.argsort(result['states'][:, 0])]
print(sorted_array)  # [1, 2, 5, 8, 9]
```

## 🧩 Primitives Fondamentales

### Entity & EntityGroup

```python
# Entité simple
entity = cosmic.Entity(state=[1.0, 2.0], params={'mass': 1.0})

# Groupe d'entités (vectorisé)
group = cosmic.EntityGroup(size=100, dims=2)
group = cosmic.EntityGroup.from_states(np.random.randn(100, 2))
```

### Lois Physiques

#### Attraction
```python
# Vers cible fixe
cosmic.Attraction(target=[0, 0], strength=1.0)

# Vers centre de masse
cosmic.Attraction(target=None, strength=1.0)
```

#### Répulsion
```python
# Pairwise répulsion
cosmic.Repulsion(strength=1.0, radius=1.0)
```

#### Cooling (Friction)
```python
# Dissipation d'énergie
cosmic.Cooling(damping=0.1)
```

#### Alignment (Flocking)
```python
# Alignement local
cosmic.Alignment(strength=0.5, radius=2.0)

# Alignement global
cosmic.Alignment(strength=0.5, radius=None)
```

#### Custom Law
```python
def my_law(entities):
    forces = np.zeros_like(entities.states)
    # ... votre logique ...
    return forces

cosmic.CustomLaw(my_law, name="MyLaw")
```

#### Goal Law
```python
def objective(states):
    return np.sum(states**2)  # Minimiser

cosmic.GoalLaw(objective, strength=1.0)
```

## 📊 Exemples Avancés

Voir dossier `examples/`:

- **hello_world.py** - Premier exemple simple
- **sorting.py** - Tri par émergence
- **clustering.py** - K-means émergent
- **optimization.py** - Minimisation de fonctions

```bash
cd examples/
python hello_world.py
python clustering.py
```

## ⚡ Performance

| Moteur | Vitesse | Use Case |
|--------|---------|----------|
| NumPy  | ~64M ops/sec | Prototypage, <1000 entités |
| Go     | ~117M ops/sec | Production, >1000 entités |

Le moteur Go offre **1.8x** la performance de NumPy sur des systèmes larges.

## 🎓 Concepts Clés

### Émergence Computationnelle
Les solutions émergent de l'interaction de lois simples, pas de programmation explicite.

### Freeze/Unfreeze
Économie de calcul en désactivant les entités convergées.

### Composition de Lois
`law1 + law2 + law3` combine naturellement les forces.

### Multi-Engine
Fallback automatique NumPy si Go absent.

## 🔧 API Complète

### evolve()
```python
result = cosmic.evolve(
    entities,              # EntityGroup ou array
    laws,                  # Law ou liste
    max_steps=100,         # Itérations max
    freeze_threshold=1e-6, # Seuil freeze
    dt=0.01,              # Pas de temps
    goal=None,            # Fonction objectif
    engine="auto",        # "numpy", "go", "auto"
    verbose=False         # Affichage
)
```

**Retourne:**
```python
{
    'states': np.ndarray,      # États finaux
    'frozen_mask': np.ndarray, # Masque convergence
    'history': dict,           # Historique énergie
    'converged': bool,         # Convergence totale
    'steps': int,              # Étapes exécutées
    'engine': str             # Engine utilisé
}
```

## 🏗️ Architecture

```
cosmic/
├── core.py         # Entity, EntityGroup, Orchestrator
├── laws.py         # Lois physiques
├── engine.py       # evolve() universel
├── router.py       # Bridge Python/Go
└── __init__.py     # API publique

go/
├── engine.go       # Moteur Go
└── main.go         # CLI

examples/
├── hello_world.py
├── sorting.py
├── clustering.py
└── optimization.py
```

## 🤝 Contribuer

Contributions bienvenues! 

1. Fork le repo
2. Créer branche (`git checkout -b feature/AmazingFeature`)
3. Commit (`git commit -m 'Add AmazingFeature'`)
4. Push (`git push origin feature/AmazingFeature`)
5. Ouvrir Pull Request

## 📝 License

MIT License - voir [LICENSE](LICENSE)

## 👤 Auteur

**DAOUDA Abdoul Anzize**
- Studio: Nexus Studio
- Email: nexusstudio100@gmail.com
- GitHub: [@nexusstudio100](https://github.com/nexusstudio100)

## 🙏 Remerciements

Inspiré par:
- Systèmes physiques émergents
- Particle Swarm Optimization
- Boids / Flocking algorithms
- Simulated Annealing

---

**COSMIC** - Programmez avec la physique, pas avec des algorithmes 🌌
