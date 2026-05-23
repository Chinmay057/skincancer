"""
Test ABCD Visualization Generation
Tests the ABCD visualizer service with sample images
"""

import cv2
import numpy as np
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(__file__))

from services.abcd_visualizer import generate_all_visualizations, normalize_to_percentage


def test_percentage_normalization():
    """Test percentage calculation for all ABCD parameters"""
    print("Testing percentage normalization...")
    
    # Test asymmetry (0-1 scale)
    assert normalize_to_percentage('asymmetry', 0.0) == 0.0
    assert normalize_to_percentage('asymmetry', 0.5) == 50.0
    assert normalize_to_percentage('asymmetry', 1.0) == 100.0
    
    # Test border (compactness ratio, 1.0 = circle, >2.0 = very irregular)
    assert normalize_to_percentage('border', 1.0) == 0.0  # Perfect circle
    assert normalize_to_percentage('border', 1.5) == 50.0  # Moderate
    assert normalize_to_percentage('border', 2.0) >= 100.0  # Very irregular
    
    # Test color (std dev, 0-60 range)
    assert normalize_to_percentage('color', 0.0) == 0.0
    assert normalize_to_percentage('color', 30.0) == 50.0
    assert normalize_to_percentage('color', 60.0) == 100.0
    
    # Test diameter (mm, 6mm = 50%)
    assert normalize_to_percentage('diameter', 0.0) == 0.0
    assert normalize_to_percentage('diameter', 3.0) == 25.0
    assert normalize_to_percentage('diameter', 6.0) == 50.0
    assert normalize_to_percentage('diameter', 9.0) == 75.0
    
    print("✓ Percentage normalization tests passed")


def create_test_mask_and_image():
    """Create a synthetic lesion mask and image for testing"""
    # Create a 500x500 image
    img = np.ones((500, 500, 3), dtype=np.uint8) * 200  # Light gray background
    
    # Create an asymmetric lesion shape
    # Ellipse for the lesion
    center = (250, 250)
    axes = (100, 70)  # Slightly asymmetric
    cv2.ellipse(img, center, axes, 30, 0, 360, (100, 50, 30), -1)  # Dark brown lesion
    
    # Add some color variation
    cv2.circle(img, (230, 230), 20, (80, 40, 20), -1)  # Darker spot
    cv2.circle(img, (270, 260), 15, (120, 60, 40), -1)  # Lighter spot
    
    # Create corresponding mask
    mask = np.zeros((500, 500), dtype=np.uint8)
    cv2.ellipse(mask, center, axes, 30, 0, 360, 255, -1)
    
    return mask, img


def test_visualization_generation():
    """Test ABCD visualization generation"""
    print("\nTesting ABCD visualization generation...")
    
    # Create test data
    mask, img = create_test_mask_and_image()
    
    # Create mock metrics
    metrics = {
        'asymmetry_index': 0.35,
        'horizontal_asymmetry': 0.30,
        'vertical_asymmetry': 0.40,
        'border_irregularity': 1.3,
        'color_variation': 25.5,
        'max_diameter_mm': 8.5,
        'min_diameter_mm': 5.2,
        'max_feret_points': ((200, 250), (300, 250))  # Mock points
    }
    
    # Generate visualizations
    result = generate_all_visualizations(mask, img, metrics)
    
    # Verify results
    assert 'asymmetry_image' in result
    assert 'diameter_image' in result
    assert 'composite_image' in result
    assert 'percentages' in result
    
    # Check that images are base64 encoded
    assert result['asymmetry_image'] is not None
    assert result['asymmetry_image'].startswith('data:image/jpeg;base64,')
    
    assert result['diameter_image'] is not None
    assert result['diameter_image'].startswith('data:image/jpeg;base64,')
    
    assert result['composite_image'] is not None
    assert result['composite_image'].startswith('data:image/jpeg;base64,')
    
    # Check percentage values
    percentages = result['percentages']
    assert 0 <= percentages['asymmetry'] <= 100
    assert 0 <= percentages['border'] <= 100
    assert 0 <= percentages['color'] <= 100
    assert 0 <= percentages['diameter'] <= 100
    
    print("✓ Visualization generation tests passed")
    print(f"  Asymmetry: {percentages['asymmetry']:.1f}%")
    print(f"  Border: {percentages['border']:.1f}%")
    print(f"  Color: {percentages['color']:.1f}%")
    print(f"  Diameter: {percentages['diameter']:.1f}%")
    
    # Save test images for manual inspection
    print("\nSaving test visualizations...")
    
    # Decode and save images (optional for debugging)
    import base64
    from io import BytesIO
    from PIL import Image as PILImage
    
    os.makedirs('test_output', exist_ok=True)
    
    # Save original test image and mask
    cv2.imwrite('test_output/test_lesion.jpg', img)
    cv2.imwrite('test_output/test_mask.png', mask)
    print("✓ Test images saved to test_output/")
    
    return result


if __name__ == '__main__':
    print("=" * 60)
    print("ABCD Visualization Test Suite")
    print("=" * 60)
    
    try:
        # Run tests
        test_percentage_normalization()
        result = test_visualization_generation()
        
        print("\n" + "=" * 60)
        print("✓ ALL TESTS PASSED!")
        print("=" * 60)
        print("\nTest visualizations generated successfully.")
        print("Check test_output/ directory for saved images.")
        
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
