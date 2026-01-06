"""
COSMIC Framework - Python/Go Router
Communication entre moteur NumPy et Go
"""

import json
import subprocess
import shutil
import os
from typing import Dict, Any, List
import numpy as np


class GoRouter:
    """
    Router pour exécution Go.
    
    Sérialise les données Python, appelle le binaire Go,
    désérialise les résultats.
    """
    
    def __init__(self, binary_path: str = None):
        """
        Initialise le router.
        
        Args:
            binary_path: Chemin vers binaire Go (None = auto-detect)
        """
        if binary_path is None:
            # Chercher binaire dans PATH ou à côté du package
            self.binary_path = self._find_binary()
        else:
            self.binary_path = binary_path
        
        if not self.binary_path:
            raise RuntimeError("Binaire Go 'cosmic-engine' non trouvé")
    
    def _find_binary(self) -> str:
        """Trouve le binaire Go."""
        # 1. Dans PATH
        binary = shutil.which("cosmic-engine")
        if binary:
            return binary
        
        # 2. À côté du package Python
        package_dir = os.path.dirname(os.path.abspath(__file__))
        local_binary = os.path.join(package_dir, "..", "bin", "cosmic-engine")
        if os.path.exists(local_binary):
            return local_binary
        
        # 3. Dans go/
        go_binary = os.path.join(package_dir, "..", "go", "cosmic-engine")
        if os.path.exists(go_binary):
            return go_binary
        
        return None
    
    def execute(
        self,
        entities,
        laws: List,
        max_steps: int,
        freeze_threshold: float,
        dt: float
    ) -> Dict[str, Any]:
        """
        Exécute évolution avec moteur Go.
        
        Args:
            entities: EntityGroup
            laws: Liste de lois
            max_steps: Nombre max d'itérations
            freeze_threshold: Seuil freeze
            dt: Pas de temps
            
        Returns:
            Résultats d'évolution
        """
        # Sérialiser données
        payload = self._serialize(entities, laws, max_steps, freeze_threshold, dt)
        
        # Appeler Go
        try:
            result = subprocess.run(
                [self.binary_path],
                input=json.dumps(payload),
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                raise RuntimeError(f"Go engine error: {result.stderr}")
            
            # Désérialiser résultat
            response = json.loads(result.stdout)
            return self._deserialize(response)
            
        except subprocess.TimeoutExpired:
            raise RuntimeError("Go engine timeout (30s)")
        except Exception as e:
            raise RuntimeError(f"Go execution failed: {e}")
    
    def _serialize(
        self,
        entities,
        laws: List,
        max_steps: int,
        freeze_threshold: float,
        dt: float
    ) -> Dict:
        """Sérialise données pour Go."""
        
        # Entités
        entities_data = {
            'states': entities.states.tolist(),
            'velocities': entities.velocities.tolist(),
            'frozen_mask': entities.frozen_mask.tolist(),
            'size': int(entities.size),
            'dims': int(entities.dims)
        }
        
        # Lois
        laws_data = []
        for law in laws:
            law_dict = {
                'type': law.__class__.__name__,
                'params': {}
            }
            
            # Paramètres selon type
            if hasattr(law, 'strength'):
                law_dict['params']['strength'] = float(law.strength)
            if hasattr(law, 'target') and law.target is not None:
                law_dict['params']['target'] = law.target.tolist()
            if hasattr(law, 'radius'):
                law_dict['params']['radius'] = float(law.radius)
            if hasattr(law, 'damping'):
                law_dict['params']['damping'] = float(law.damping)
            
            laws_data.append(law_dict)
        
        # Configuration
        config = {
            'max_steps': int(max_steps),
            'freeze_threshold': float(freeze_threshold),
            'dt': float(dt)
        }
        
        return {
            'entities': entities_data,
            'laws': laws_data,
            'config': config
        }
    
    def _deserialize(self, response: Dict) -> Dict[str, Any]:
        """Désérialise résultat Go."""
        
        # Convertir listes en arrays NumPy
        states = np.array(response['states'], dtype=np.float64)
        frozen_mask = np.array(response['frozen_mask'], dtype=bool)
        
        # Historique
        history = {
            'energy': response['history']['energy'],
            'frozen_count': response['history']['frozen_count'],
            'active_count': response['history']['active_count']
        }
        
        return {
            'states': states,
            'frozen_mask': frozen_mask,
            'history': history,
            'converged': response['converged'],
            'steps': response['steps']
        }


def check_go_available() -> bool:
    """
    Vérifie si le moteur Go est disponible.
    
    Returns:
        True si Go disponible
    """
    try:
        router = GoRouter()
        return True
    except:
        return False


def get_engine_info() -> Dict[str, Any]:
    """
    Retourne informations sur les engines disponibles.
    
    Returns:
        Dict avec numpy et go status
    """
    info = {
        'numpy': True,  # Toujours disponible
        'go': check_go_available()
    }
    
    if info['go']:
        try:
            router = GoRouter()
            info['go_binary'] = router.binary_path
        except:
            pass
    
    return info
