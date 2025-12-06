import os
import json
import glob
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()


class ImageAnalysisService:
    """Service for matching images to user queries using predefined metadata."""
    
    # Predefined metadata for all images
    IMAGE_METADATA = {
        "bp1_map_pocket_clearance.png": {
            "title": "Espacio entre Portaobjetos y Controles del Asiento",
            "description": "Ilustra el espacio libre requerido entre el portaobjetos de la puerta y el asiento, destacando la holgura necesaria para acceder a los controles del asiento.",
            "keywords": "espacio, portaobjetos, puerta, asiento, controles, holgura, clearance, pocket, map"
        },
        "bp2_trim_foot_zones.png": {
            "title": "Zonas de Interfaz del 'Trim Foot'",
            "description": "Modelo CAD que muestra las 3 zonas de la interfaz 'Trim Foot' y sus medidas requeridas: Zona 1 (0mm), Transición (1.5mm) y Zona 2 (3mm).",
            "keywords": "trim, foot, zonas, interfaz, medidas, CAD, transición, zones"
        },
        "bp3_scope.png": {
            "title": "Alcance - Manijas 'Pull Handle' vs. 'Pull Cup'",
            "description": "Ejemplos visuales que diferencian las manijas 'Pull Handle' (cubiertas por esta práctica) de las 'Pull Cup' (excluidas de esta práctica).",
            "keywords": "manijas, pull, handle, cup, alcance, scope, diferencias"
        },
        "bp3_handle_zone.png": {
            "title": "Zona de 360° de la Manija 'Pull Handle'",
            "description": "Detalle fotográfico de una 'Pull Handle' que resalta su zona de agarre e interfaz completa de 360° con el panel de la puerta.",
            "keywords": "manija, pull, handle, zona, agarre, 360, grados, puerta, panel"
        },
        "bp3_attachment.png": {
            "title": "Ubicación de Sujetadores de la Manija",
            "description": "Vista CAD de la estructura de la manija, señalando las ubicaciones de los puntos de anclaje usados para fijarla a la lámina de la puerta con al menos dos sujetadores.",
            "keywords": "manija, sujetadores, anclaje, attachment, CAD, estructura, puerta, lámina"
        },
        "bp4_pull_cup.png": {
            "title": "Ejemplo de Manija 'Pull Cup'",
            "description": "Ejemplo de un diseño 'Pull Cup', el cual se integra en el panel y se sujeta a la lámina metálica con un solo tornillo.",
            "keywords": "pull, cup, manija, diseño, panel, tornillo, lámina, metálica"
        },
        "bp5_buckle_location.png": {
            "title": "Tipos de Anclaje de Hebilla (Asiento vs. Carrocería)",
            "description": "Diagrama que compara las dos configuraciones de anclaje de la hebilla del cinturón: fijada al asiento o fijada a la carrocería del vehículo.",
            "keywords": "hebilla, buckle, cinturón, anclaje, asiento, carrocería, seguridad, location, belt"
        },
        "bp5_latch_gap.png": {
            "title": "Espacio Requerido entre Pestaña (Latch) y Panel",
            "description": "Detalle que muestra el espacio libre (gap) requerido entre la pestaña (latch) del cinturón y el panel de la puerta para evitar daños.",
            "keywords": "latch, gap, espacio, pestaña, cinturón, panel, puerta, holgura, belt"
        },
        "bp6_label_location.png": {
            "title": "Ubicación y Guía para Colocación de Etiqueta",
            "description": "Ubicación designada en el panel de la puerta para la etiqueta de información. Debe ser un área plana y se recomienda una línea guía para su colocación.",
            "keywords": "etiqueta, label, ubicación, location, panel, puerta, guía, información"
        },
        "bp7_rack_transport.png": {
            "title": "Cinta de Protección para Transporte en Racks",
            "description": "Indica la colocación de cinta protectora (100x100mm) en las esquinas superiores del panel para evitar daños durante el transporte en racks.",
            "keywords": "cinta, protección, transporte, rack, panel, esquinas, daños, protection, transport"
        },
        "bp7_export_coverage.png": {
            "title": "Cobertura de Cinta para Vehículos de Exportación",
            "description": "Zonas de cobertura de cinta protectora (Superior, Reposabrazos e Inferior) que se requieren específicamente para vehículos de exportación.",
            "keywords": "cinta, cobertura, exportación, export, vehículos, protección, zonas, coverage"
        }
    }
    
    def __init__(self, images_dir: str = None, cache_file: str = None):
        """
        Initialize Image Analysis service.
        
        Args:
            images_dir: Directory containing images. Defaults to static/images/BP
            cache_file: Path to cache file (not used, kept for compatibility)
        """
        if images_dir is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(os.path.dirname(current_dir))
            images_dir = os.path.join(project_root, 'static', 'images', 'BP')
        
        self.images_dir = images_dir
        self.image_descriptions = self.IMAGE_METADATA.copy()
    
    def analyze_all_images(self, force_rebuild: bool = False):
        """
        Load image metadata (already predefined).
        
        Args:
            force_rebuild: Not used, kept for compatibility
        """
        print(f"Loaded {len(self.image_descriptions)} image descriptions")
    
    def calculate_similarity(self, query: str, description: str, keywords: str) -> float:
        """
        Calculate similarity between query and image metadata.
        
        Args:
            query: User query
            description: Image description
            keywords: Image keywords
            
        Returns:
            Similarity score (0-1)
        """
        query_lower = query.lower()
        description_lower = description.lower()
        keywords_lower = keywords.lower()
        
        # Combine description and keywords
        combined_text = f"{description_lower} {keywords_lower}"
        
        # Simple word overlap scoring
        query_words = set(query_lower.split())
        text_words = set(combined_text.split())
        
        if not query_words or not text_words:
            return 0.0
        
        # Calculate Jaccard similarity
        intersection = query_words.intersection(text_words)
        union = query_words.union(text_words)
        
        return len(intersection) / len(union) if union else 0.0
    
    def get_relevant_images(self, query: str, k: int = 3) -> List[Dict[str, str]]:
        """
        Get most relevant images for a query.
        
        Args:
            query: User query
            k: Number of images to return
            
        Returns:
            List of dictionaries with filename, title, description, and score
        """
        if not self.image_descriptions:
            print("No image descriptions available.")
            return []
        
        # Calculate similarity scores
        scores = []
        for filename, metadata in self.image_descriptions.items():
            score = self.calculate_similarity(
                query,
                metadata.get('description', ''),
                metadata.get('keywords', '')
            )
            scores.append({
                'filename': filename,
                'title': metadata.get('title', ''),
                'description': metadata.get('description', ''),
                'score': score
            })
        
        # Sort by score and return top k
        scores.sort(key=lambda x: x['score'], reverse=True)
        
        # Lower threshold to 0.05 for better matching
        relevant_images = [img for img in scores if img['score'] > 0.05]
        
        return relevant_images[:k]
