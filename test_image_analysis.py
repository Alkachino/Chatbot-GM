"""
Simple test script for Image Analysis Service (without Django)
"""
import os
import sys

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# Mock Django static function
class MockStatic:
    @staticmethod
    def static(path):
        return f"/static/{path}"

sys.modules['django'] = type(sys)('django')
sys.modules['django.templatetags'] = type(sys)('django.templatetags')
sys.modules['django.templatetags.static'] = MockStatic()

def test_basic_functionality():
    """Test basic image analysis functionality"""
    print("=" * 60)
    print("Testing Image Analysis Service - Basic Functionality")
    print("=" * 60)
    
    try:
        from myapp.utils.image_analysis_service import ImageAnalysisService
        
        # Initialize service
        print("\n✓ ImageAnalysisService imported successfully")
        
        # Check if images directory exists
        images_dir = os.path.join(project_root, 'static', 'images', 'BP')
        if os.path.exists(images_dir):
            image_count = len([f for f in os.listdir(images_dir) if f.endswith('.png')])
            print(f"✓ Found {image_count} PNG images in {images_dir}")
        else:
            print(f"⚠ Images directory not found: {images_dir}")
        
        # Check cache directory
        cache_dir = os.path.join(project_root, 'myapp', 'data')
        if os.path.exists(cache_dir):
            print(f"✓ Cache directory exists: {cache_dir}")
        else:
            print(f"⚠ Cache directory not found: {cache_dir}")
        
        print("\n" + "=" * 60)
        print("✅ Basic checks completed!")
        print("=" * 60)
        print("\nTo fully test the image analysis:")
        print("1. Make sure HF_API_TOKEN is set in .env")
        print("2. Run: python manage.py runserver")
        print("3. The service will analyze images on first startup")
        print("4. Check console for 'Image analysis service initialized'")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_basic_functionality()
    sys.exit(0 if success else 1)
