import numpy as np
from sklearn.cluster import KMeans
from typing import List, Tuple, Dict
from utils.image_utils import prepare_image_for_processing, get_complementary_color_rgb, lab_to_rgb
from skimage.color import rgb2lab
from PIL import Image

class ColorExtractor:
    """Servizio per l'estrazione dei colori dominanti"""
    
    def __init__(self, max_image_size: Tuple[int, int] = (1000, 1000)):
        self.max_image_size = max_image_size
    
    def extract_colors_kmeans(self, image: Image.Image, num_colors: int = 6) -> Dict:
        """Estrae i colori dominanti usando K-Means"""
        # Prepara l'immagine
        image_array = prepare_image_for_processing(image, self.max_image_size)
        
        # Riformatta i pixel per il clustering
        pixels = image_array.reshape(-1, 3)
        
        # Converti RGB a LAB per un clustering migliore
        pixels_lab = rgb2lab(pixels.astype(np.float64) / 255.0)
        
        # Normalizza i canali LAB
        # L: 0-100, a: -128-127, b: -128-127
        pixels_normalized = pixels_lab.copy()
        pixels_normalized[:, 0] = pixels_lab[:, 0] / 100.0  # Normalizza L a 0-1
        pixels_normalized[:, 1] = (pixels_lab[:, 1] + 128) / 256.0  # Normalizza a a 0-1
        pixels_normalized[:, 2] = (pixels_lab[:, 2] + 128) / 256.0  # Normalizza b a 0-1
        
        # Pesi per enfatizzare la componente cromatica
        weights = np.array([0.7, 2.0, 2.0])
        pixels_weighted = pixels_normalized * weights
        
        # Esegui K-Means
        kmeans = KMeans(
            n_clusters=num_colors,
            init='k-means++',
            n_init=20,
            max_iter=1000,
            tol=1e-8,
            random_state=42,
            algorithm='lloyd',
            verbose=0
        )
        kmeans.fit(pixels_weighted)
        
        # Ottieni i centri dei cluster in LAB normalizzati
        lab_centers_normalized = kmeans.cluster_centers_ / weights
        
        # De-normalizza i centri LAB
        lab_centers = np.zeros_like(lab_centers_normalized)
        lab_centers[:, 0] = lab_centers_normalized[:, 0] * 100.0  # L
        lab_centers[:, 1] = (lab_centers_normalized[:, 1] * 256.0) - 128  # a
        lab_centers[:, 2] = (lab_centers_normalized[:, 2] * 256.0) - 128  # b
        
        # Ordina i colori per frequenza
        unique, counts = np.unique(kmeans.labels_, return_counts=True)
        color_freq = list(zip(lab_centers, counts))
        color_freq.sort(key=lambda x: x[1], reverse=True)
        
        # Converti i centri LAB in RGB
        colors_rgb = []
        for lab_center, _ in color_freq:
            rgb_color = lab_to_rgb(lab_center)
            colors_rgb.append(rgb_color)
        
        # Estrai complementari
        complementars = self.extract_colors_complementars(colors_rgb)
        
        return {
            'colors': colors_rgb,
            'complementars': complementars
        }

    def extract_colors_complementars(self, colors: List[Tuple[int, int, int]]) -> List[Tuple[int, int, int]]:
        """Estrae i colori complementari"""
        complementary = []
        
        for color in colors:
            comp = get_complementary_color_rgb(color)
            complementary.append(comp)
        
        return complementary