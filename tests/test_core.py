"""
Tests unitaires pour cosmic.core
"""

import sys
sys.path.insert(0, '..')

import numpy as np
import cosmic


def test_entity_creation():
    """Test création d'entité."""
    entity = cosmic.Entity(state=[1.0, 2.0])
    
    assert entity.state.shape == (2,)
    assert entity.velocity.shape == (2,)
    assert not entity.frozen
    assert isinstance(entity.params, dict)
    
    print("✅ test_entity_creation")


def test_entity_group_creation():
    """Test création de groupe."""
    group = cosmic.EntityGroup(size=10, dims=2)
    
    assert group.size == 10
    assert group.dims == 2
    assert group.states.shape == (10, 2)
    assert group.velocities.shape == (10, 2)
    assert group.frozen_mask.shape == (10,)
    
    print("✅ test_entity_group_creation")


def test_entity_group_from_states():
    """Test création depuis array."""
    states = np.random.randn(5, 3)
    group = cosmic.EntityGroup.from_states(states)
    
    assert group.size == 5
    assert group.dims == 3
    assert np.allclose(group.states, states)
    
    print("✅ test_entity_group_from_states")


def test_freeze_unfreeze():
    """Test freeze/unfreeze."""
    group = cosmic.EntityGroup(size=5, dims=2)
    
    # Freeze une entité
    group.freeze_entity(0)
    assert group.frozen_mask[0]
    assert np.allclose(group.velocities[0], 0)
    
    # Unfreeze
    group.unfreeze_entity(0)
    assert not group.frozen_mask[0]
    
    # Freeze all
    group.freeze_all()
    assert np.all(group.frozen_mask)
    
    # Unfreeze all
    group.unfreeze_all()
    assert not np.any(group.frozen_mask)
    
    print("✅ test_freeze_unfreeze")


def test_kinetic_energy():
    """Test calcul énergie cinétique."""
    group = cosmic.EntityGroup(size=3, dims=2)
    group.velocities = np.array([[1, 0], [0, 1], [1, 1]], dtype=np.float64)
    
    # Énergie = 0.5 * (1 + 1 + 2) = 2.0
    energy = group.kinetic_energy()
    assert np.isclose(energy, 2.0)
    
    # Freeze une entité
    group.freeze_entity(2)
    energy = group.kinetic_energy()
    assert np.isclose(energy, 1.0)  # Seulement [1,0] et [0,1]
    
    print("✅ test_kinetic_energy")


def test_apply_forces():
    """Test application de forces."""
    group = cosmic.EntityGroup(size=2, dims=2)
    group.states = np.array([[0, 0], [1, 1]], dtype=np.float64)
    group.velocities = np.zeros((2, 2), dtype=np.float64)
    
    forces = np.array([[1, 0], [0, 1]], dtype=np.float64)
    dt = 0.1
    
    group.apply_forces(forces, dt)
    
    # Vélocité devrait être forces * dt
    assert np.allclose(group.velocities[0], [0.1, 0])
    assert np.allclose(group.velocities[1], [0, 0.1])
    
    print("✅ test_apply_forces")


def test_check_freezing():
    """Test détection auto freeze."""
    group = cosmic.EntityGroup(size=3, dims=2)
    group.velocities = np.array([[1e-7, 0], [1, 0], [0, 1e-7]], dtype=np.float64)
    
    newly_frozen = group.check_freezing(threshold=1e-6)
    
    # Entités 0 et 2 devraient être frozen
    assert newly_frozen == 2
    assert group.frozen_mask[0]
    assert not group.frozen_mask[1]
    assert group.frozen_mask[2]
    
    print("✅ test_check_freezing")


def test_orchestrator():
    """Test orchestrateur."""
    group = cosmic.EntityGroup(size=5, dims=2)
    orchestrator = cosmic.Orchestrator(group)
    
    # Ajouter loi
    orchestrator.add_law(cosmic.Cooling(0.1))
    
    assert len(orchestrator.laws) == 1
    
    print("✅ test_orchestrator")


def run_all_tests():
    """Exécute tous les tests."""
    print("🧪 Running Core Tests\n")
    
    test_entity_creation()
    test_entity_group_creation()
    test_entity_group_from_states()
    test_freeze_unfreeze()
    test_kinetic_energy()
    test_apply_forces()
    test_check_freezing()
    test_orchestrator()
    
    print("\n✅ All tests passed!")


if __name__ == "__main__":
    run_all_tests()
