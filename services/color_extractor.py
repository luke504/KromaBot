import numpy as np
from sklearn.cluster import MiniBatchKMeans
from typing import List, Tuple
from utils.image_utils import prepare_image_for_processing
from utils.color_utils import get_complementary_color_rgb

class ColorExtractor:
    """Servizio per l'estrazione dei colori dominanti"""
    
    def __init__(self, max_image_size: Tuple[int, int] = (1000, 1000)):
        self.max_image_size = max_image_size
    
    def extract_colors_kmeans(self, image, num_colors: int = 6) -> List[Tuple[int, int, int]]:
        """Estrae i colori dominanti usando K-Means"""
        # Prepara i pixel per l'elaborazione
        pixels = prepare_image_for_processing(image, self.max_image_size)
        
        # Applica K-Means
        kmeans = MiniBatchKMeans(
            n_clusters=num_colors, 
            n_init=10, 
            random_state=42,
            max_iter=100,
            batch_size=1024
        )
        kmeans.fit(pixels)
        
        # Ordina i colori per frequenza
        unique, counts = np.unique(kmeans.labels_, return_counts=True)
        color_freq = list(zip(kmeans.cluster_centers_, counts))
        color_freq.sort(key=lambda x: x[1], reverse=True)
        
        # Restituisce solo i colori (senza frequenze)
        colors = [color.astype(int).tolist() for color, _ in color_freq]
        complementars = self.extract_colors_complementars(colors)
        return { 'colors': [tuple(color) for color in colors], 'complementars': [tuple(color) for color in complementars] }

    def extract_colors_complementars(self, colors: List[Tuple[int, int, int]]):
        """Estrae i colori complementari"""
        complementary = []
    
        for color in colors:
            comp = get_complementary_color_rgb(color)
            complementary.append(comp)
        
        return complementary