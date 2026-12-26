import numpy as np
from sklearn.cluster import KMeans
from typing import List, Tuple, Dict
from PIL import Image
import logging

from utils.image_utils import prepare_image_for_processing, get_complementary_color_rgb, lab_to_rgb
from skimage.color import rgb2lab

logger = logging.getLogger(__name__)

class ColorExtractor:
    """Servizio per l'estrazione dei colori dominanti ottimizzato per produzione"""
    
    def __init__(self, max_image_size: Tuple[int, int] = (800, 800), max_pixels: int = 20000):
        self.max_image_size = max_image_size
        self.max_pixels = max_pixels # Limite pixel per evitare OOM e timeout

    def extract_colors_kmeans(self, image: Image.Image, num_colors: int = 6) -> Dict[str, List[Tuple[int, int, int]]]:
        """Estrae i colori dominanti usando K-Means con subsampling"""
        image_array = prepare_image_for_processing(image, self.max_image_size)
        pixels = image_array.reshape(-1, 3)
        
        # SUBSAMPLING: Cruciale per performance e memoria su Fly.io
        if len(pixels) > self.max_pixels:
            indices = np.random.choice(len(pixels), self.max_pixels, replace=False)
            pixels = pixels[indices]
            logger.debug(f"Subsampling attivato: ridotti a {self.max_pixels} pixel")

        # Converti RGB a LAB
        pixels_lab = rgb2lab(pixels.astype(np.float64) / 255.0)
        
        # Normalizza i canali LAB (L: 0-100, a/b: -128-127)
        pixels_normalized = np.empty_like(pixels_lab)
        pixels_normalized[:, 0] = pixels_lab[:, 0] / 100.0
        pixels_normalized[:, 1] = (pixels_lab[:, 1] + 128) / 256.0
        pixels_normalized[:, 2] = (pixels_lab[:, 2] + 128) / 256.0
        
        # Pesi per enfatizzare la componente cromatica (Hue/Saturation)
        weights = np.array([0.7, 2.0, 2.0])
        pixels_weighted = pixels_normalized * weights
        
        # Sicurezza: non chiedere più cluster dei colori unici disponibili
        unique_colors_count = len(np.unique(pixels, axis=0))
        actual_clusters = max(1, min(num_colors, unique_colors_count))
        
        if actual_clusters < num_colors:
            logger.warning(f"Immagine con pochi colori unici. Richiesti {num_colors}, usati {actual_clusters}")

        # K-Means ottimizzato (n_init e max_iter ridotti per velocità)
        kmeans = KMeans(
            n_clusters=actual_clusters,
            init='k-means++',
            n_init=10,
            max_iter=300,
            random_state=42,
            algorithm='lloyd'
        )
        kmeans.fit(pixels_weighted)
        
        # De-normalizza i centri LAB
        lab_centers_normalized = kmeans.cluster_centers_ / weights
        lab_centers = np.empty_like(lab_centers_normalized)
        lab_centers[:, 0] = lab_centers_normalized[:, 0] * 100.0
        lab_centers[:, 1] = (lab_centers_normalized[:, 1] * 256.0) - 128
        lab_centers[:, 2] = (lab_centers_normalized[:, 2] * 256.0) - 128
        
        # Ordina per frequenza
        unique, counts = np.unique(kmeans.labels_, return_counts=True)
        color_freq = list(zip(lab_centers, counts))
        color_freq.sort(key=lambda x: x[1], reverse=True)
        
        # Converti in RGB e calcola complementari
        colors_rgb = [lab_to_rgb(center) for center, _ in color_freq]
        complementars = [get_complementary_color_rgb(c) for c in colors_rgb]
        
        return {
            'colors': colors_rgb,
            'complementars': complementars
        }