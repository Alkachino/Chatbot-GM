import os
import json
import glob
import base64
from typing import List, Dict, Tuple
from huggingface_hub import InferenceClient
from dotenv import load_dotenv
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

load_dotenv()


class ImageAnalysisService:
    """Service for analyzing images and matching them to user queries."""
    
    def __init__(self, images_dir: str = None, cache_file: str = None):
        """
        Initialize Image Analysis service.
        
        Args:
            images_dir: Directory containing images. Defaults to static/images/BP
            cache_file: Path to cache file. Defaults to myapp/data/image_descriptions.json
        """
        if images_dir is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(os.path.dirname(current_dir))
            images_dir = os.path.join(project_root, 'static', 'images', 'BP')
        
        if cache_file is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(os.path.dirname(current_dir))
            cache_file = os.path.join(project_root, 'myapp', 'data', 'image_descriptions.json')
        
        self.images_dir = images_dir
        self.cache_file = cache_file
        self.image_descriptions = {}
        self.hf_token = os.getenv('HF_API_TOKEN')
        
        if not self.hf_token:
            raise ValueError("HF_API_TOKEN not found in environment variables")
    
    def encode_image_to_base64(self, image_path: str) -> str:
        """
        Encode image to base64 string.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Base64 encoded string
        """
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    def analyze_image(self, image_path: str) -> Dict[str, str]:
        """
        Analyze a single image using vision model.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary with title, description, and keywords
        """
        print(f"Analyzing image: {os.path.basename(image_path)}")
        
        try:
            # Encode image
            base64_image = self.encode_image_to_base64(image_path)
            
            # Create client
            client = InferenceClient(provider="nebius", api_key=self.hf_token)
            
            # Prompt for image analysis
            prompt = """Analiza esta imagen técnica de General Motors y proporciona:
1. Un título corto y descriptivo (máximo 10 palabras)
2. Una descripción detallada de lo que muestra la imagen (2-3 oraciones)
3. Palabras clave relevantes (separadas por comas)

Responde en formato JSON:
{
    "titulo": "...",
    "descripcion": "...",
    "palabras_clave": "..."
}"""
            
            # Call vision model
            response = client.chat.completions.create(
                model="deepseek-ai/DeepSeek-V3-0324",
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{base64_image}"
                            }
                        }
                    ]
                }],
                max_tokens=300,
                temperature=0.3
            )
            
            # Parse response
            llm_output = response.choices[0].message.content
            
            # Clean JSON if wrapped in code blocks
            if llm_output.strip().startswith('```json'):
                llm_output = llm_output.strip().replace('```json', '').replace('```', '').strip()
            elif llm_output.strip().startswith('```'):
                llm_output = llm_output.strip().replace('```', '').strip()
            
            metadata = json.loads(llm_output)
            
            return {
                "title": metadata.get("titulo", ""),
                "description": metadata.get("descripcion", ""),
                "keywords": metadata.get("palabras_clave", "")
            }
            
        except Exception as e:
            print(f"Error analyzing image {image_path}: {str(e)}")
            # Fallback to filename-based metadata
            filename = os.path.basename(image_path)
            return {
                "title": filename.replace('.png', '').replace('_', ' ').title(),
                "description": f"Imagen técnica: {filename}",
                "keywords": filename.replace('.png', '').replace('_', ', ')
            }
    
    def analyze_all_images(self, force_rebuild: bool = False):
        """
        Analyze all images in the directory.
        
        Args:
            force_rebuild: If True, re-analyze all images even if cache exists
        """
        # Try to load from cache first
        if not force_rebuild and os.path.exists(self.cache_file):
            try:
                print("Loading cached image descriptions...")
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    self.image_descriptions = json.load(f)
                print(f"Loaded {len(self.image_descriptions)} cached image descriptions")
                return
            except Exception as e:
                print(f"Error loading cache: {str(e)}. Rebuilding...")
        
        # Analyze all images
        print("Analyzing images...")
        image_files = glob.glob(os.path.join(self.images_dir, "*.png"))
        
        if not image_files:
            print(f"Warning: No PNG files found in {self.images_dir}")
            return
        
        print(f"Found {len(image_files)} images to analyze")
        
        for image_path in image_files:
            filename = os.path.basename(image_path)
            metadata = self.analyze_image(image_path)
            self.image_descriptions[filename] = metadata
        
        # Save to cache
        self.save_descriptions()
        print(f"Analyzed and cached {len(self.image_descriptions)} images")
    
    def save_descriptions(self):
        """Save image descriptions to cache file."""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(self.cache_file), exist_ok=True)
            
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.image_descriptions, f, ensure_ascii=False, indent=2)
            print(f"Saved image descriptions to {self.cache_file}")
        except Exception as e:
            print(f"Error saving descriptions: {str(e)}")
    
    def load_cached_descriptions(self):
        """Load image descriptions from cache file."""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    self.image_descriptions = json.load(f)
                return True
            except Exception as e:
                print(f"Error loading cache: {str(e)}")
                return False
        return False
    
    def get_text_embedding(self, text: str) -> List[float]:
        """
        Get embedding for text using simple TF-IDF-like approach.
        For production, consider using sentence-transformers.
        
        Args:
            text: Text to embed
            
        Returns:
            List of floats representing the embedding
        """
        # Simple word-based embedding (can be improved with sentence-transformers)
        words = text.lower().split()
        # Create a simple bag-of-words representation
        # This is a placeholder - in production, use proper embeddings
        return words
    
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
            print("No image descriptions available. Run analyze_all_images() first.")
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
        
        # Filter out images with very low scores (< 0.1)
        relevant_images = [img for img in scores if img['score'] > 0.1]
        
        return relevant_images[:k]
