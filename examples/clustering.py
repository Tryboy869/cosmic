"""
COSMIC Example: Clustering by Emergence
K-means par physique émergente
"""

import sys
sys.path.insert(0, '..')

import numpy as np
import cosmic


def cluster_kmeans(data, k=3, visualize=False):
    """
    Clustering K-means par émergence.
    
    Principe:
    - Initialiser K centres aléatoires
    - Attraction vers centre le plus proche
    - Repulsion entre centres
    - Centres émergent naturellement
    
    Args:
        data: Données à clusteriser (n, dims)
        k: Nombre de clusters
        visualize: Afficher évolution
        
    Returns:
        labels: Assignation de cluster pour chaque point
        centers: Centres finaux des clusters
    """
    n, dims = data.shape
    
    # Initialiser centres aléatoires
    center_indices = np.random.choice(n, k, replace=False)
    centers = data[center_indices].copy()
    
    # Créer EntityGroup pour centres
    center_group = cosmic.EntityGroup.from_states(centers)
    
    # Lois pour centres:
    # 1. Attraction vers points assignés (moyenne)
    def attraction_to_points(entities):
        """Attire centres vers moyenne de leurs points."""
        forces = np.zeros_like(entities.states)
        
        # Assigner points aux centres
        distances = np.zeros((n, k))
        for i in range(k):
            diff = data - entities.states[i]
            distances[:, i] = np.linalg.norm(diff, axis=1)
        
        labels = np.argmin(distances, axis=1)
        
        # Force vers moyenne des points assignés
        for i in range(k):
            if entities.frozen_mask[i]:
                continue
            
            cluster_points = data[labels == i]
            if len(cluster_points) > 0:
                mean_pos = np.mean(cluster_points, axis=0)
                forces[i] = 0.5 * (mean_pos - entities.states[i])
        
        return forces
    
    # 2. Repulsion entre centres
    repulsion = cosmic.Repulsion(strength=0.3, radius=5.0)
    
    # 3. Cooling
    cooling = cosmic.Cooling(damping=0.15)
    
    # Composer lois
    attraction = cosmic.CustomLaw(attraction_to_points, name="ClusterAttraction")
    laws = [attraction, repulsion, cooling]
    
    # Évoluer
    result = cosmic.evolve(
        center_group,
        laws,
        max_steps=50,
        freeze_threshold=1e-3,
        verbose=visualize
    )
    
    # Centres finaux
    final_centers = result['states']
    
    # Assigner labels finaux
    distances = np.zeros((n, k))
    for i in range(k):
        diff = data - final_centers[i]
        distances[:, i] = np.linalg.norm(diff, axis=1)
    
    labels = np.argmin(distances, axis=1)
    
    return labels, final_centers


def generate_clusters(n_samples=300, n_clusters=3, dims=2):
    """Génère données synthétiques avec clusters."""
    data = []
    true_labels = []
    
    for i in range(n_clusters):
        # Centre aléatoire
        center = np.random.randn(dims) * 5
        
        # Points autour du centre
        points = center + np.random.randn(n_samples // n_clusters, dims) * 0.8
        data.append(points)
        true_labels.extend([i] * (n_samples // n_clusters))
    
    data = np.vstack(data)
    true_labels = np.array(true_labels)
    
    return data, true_labels


def main():
    """Exemple de clustering."""
    print("🌌 COSMIC Clustering Example\n")
    
    # Générer données
    data, true_labels = generate_clusters(n_samples=300, n_clusters=3, dims=2)
    print(f"Données: {data.shape[0]} points, {data.shape[1]} dimensions")
    
    # Clustering par émergence
    labels, centers = cluster_kmeans(data, k=3, visualize=True)
    
    print(f"\nCentres trouvés:")
    for i, center in enumerate(centers):
        print(f"  Cluster {i}: {center}")
    
    # Calculer pureté
    from collections import Counter
    purity = 0.0
    for i in range(3):
        cluster_points = true_labels[labels == i]
        if len(cluster_points) > 0:
            most_common = Counter(cluster_points).most_common(1)[0][1]
            purity += most_common
    
    purity /= len(data)
    print(f"\n📊 Pureté: {purity:.2%}")
    
    # Visualisation (optionnel)
    try:
        import matplotlib.pyplot as plt
        
        plt.figure(figsize=(12, 5))
        
        # True labels
        plt.subplot(121)
        plt.scatter(data[:, 0], data[:, 1], c=true_labels, cmap='viridis', alpha=0.6)
        plt.title("True Labels")
        plt.axis('equal')
        
        # COSMIC labels
        plt.subplot(122)
        plt.scatter(data[:, 0], data[:, 1], c=labels, cmap='viridis', alpha=0.6)
        plt.scatter(centers[:, 0], centers[:, 1], c='red', s=200, marker='X', edgecolors='black', label='Centers')
        plt.title("COSMIC Clustering")
        plt.legend()
        plt.axis('equal')
        
        plt.tight_layout()
        plt.savefig('clustering_result.png', dpi=150)
        print("\n✅ Visualisation sauvegardée: clustering_result.png")
        
    except ImportError:
        print("\n⚠️ matplotlib non disponible, pas de visualisation")


if __name__ == "__main__":
    main()
