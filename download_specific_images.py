import os
import django
import requests
from pathlib import Path
import time

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mobikart_project.settings')
django.setup()

from shop.models import Product

MEDIA_DIR = Path('media/products')
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

# More specific image mappings
DETAILED_IMAGES = {
    # iPhones
    'iPhone 15 Pro Max': 'https://images.unsplash.com/photo-1696446702183-cbd50c2e6f0f',
    'iPhone 15 Pro': 'https://images.unsplash.com/photo-1696446702183-cbd50c2e6f0f',
    
    # Samsung Flagship
    'Samsung Galaxy S24 Ultra': 'https://images.unsplash.com/photo-1610945415295-d9bbf067e59c',
    'Samsung Galaxy S24': 'https://images.unsplash.com/photo-1610945415295-d9bbf067e59c',
    
    # Google Pixel
    'Google Pixel 8 Pro': 'https://images.unsplash.com/photo-1598327105666-5b89351aff97',
    'Google Pixel': 'https://images.unsplash.com/photo-1598327105666-5b89351aff97',
    
    # OnePlus
    'OnePlus 12': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9',
    'OnePlus': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9',
    
    # Xiaomi
    'Xiaomi 14': 'https://images.unsplash.com/photo-1592286927505-038555b1a785',
    'Xiaomi': 'https://images.unsplash.com/photo-1592286927505-038555b1a785',
    'Redmi': 'https://images.unsplash.com/photo-1591337676887-a217a6970a8a',
    
    # Mid-range
    'Samsung Galaxy A': 'https://images.unsplash.com/photo-1585060544812-6b45742d762f',
    'Nothing Phone': 'https://images.unsplash.com/photo-1678652122354-eee52d7c7498',
    'Motorola': 'https://images.unsplash.com/photo-1605236453806-6ff36851218e',
    'Realme': 'https://images.unsplash.com/photo-1574944985070-8f3ebc6b79d2',
    'Poco': 'https://images.unsplash.com/photo-1591337676887-a217a6970a8a',
    
    # Gaming
    'ASUS ROG': 'https://images.unsplash.com/photo-1550009158-9ebf69173e03',
    'Red Magic': 'https://images.unsplash.com/photo-1556656793-08538906a9f8',
    
    # Foldables
    'Z Fold': 'https://images.unsplash.com/photo-1610945415295-d9bbf067e59c',
    'Z Flip': 'https://images.unsplash.com/photo-1585060544812-6b45742d762f',
    
    # Tablets
    'iPad': 'https://images.unsplash.com/photo-1561154464-82e9adf32764',
    'Galaxy Tab': 'https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0',
    
    # Smartwatches
    'Apple Watch': 'https://images.unsplash.com/photo-1579586337278-3befd40fd17a',
    'Galaxy Watch': 'https://images.unsplash.com/photo-1508685096489-7aacd43bd3b1',
    'Noise': 'https://images.unsplash.com/photo-1523395243481-163f8f6155ab',
    
    # Audio
    'AirPods': 'https://images.unsplash.com/photo-1606841837239-c5a1a4a07af7',
    'Sony WH': 'https://images.unsplash.com/photo-1545127398-14699f92334b',
    'Buds': 'https://images.unsplash.com/photo-1590658268037-6bf12165a8df',
    'boAt': 'https://images.unsplash.com/photo-1572536147248-ac59a8abfa4b',
    'JBL': 'https://images.unsplash.com/photo-1608043152269-423dbba4e7e1',
    
    # Charging
    'Power Bank': 'https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5',
    'Charger': 'https://images.unsplash.com/photo-1591290619762-c588f5271918',
    'Cable': 'https://images.unsplash.com/photo-1583863788434-e58a36330cf0',
    
    # Cases
    'Case': 'https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb',
    'Spigen': 'https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb',
    
    # Screen Protectors
    'Screen': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9',
    'Glass': 'https://images.unsplash.com/photo-1585060544812-6b45742d762f',
    
    # Photography
    'DJI': 'https://images.unsplash.com/photo-1617055883976-c7e4c88a339b',
    'Gimbal': 'https://images.unsplash.com/photo-1617055883976-c7e4c88a339b',
    'Tripod': 'https://images.unsplash.com/photo-1606988890761-9f0f5a436953',
    'Ring Light': 'https://images.unsplash.com/photo-1516975080664-ed2fc6a32937',
    'Lens': 'https://images.unsplash.com/photo-1502920917128-1aa500764cbd',
}

def find_best_match(product_name):
    """Find the best matching image URL"""
    # Exact match
    if product_name in DETAILED_IMAGES:
        return DETAILED_IMAGES[product_name]
    
    # Partial match (longest match wins)
    matches = []
    for key, url in DETAILED_IMAGES.items():
        if key.lower() in product_name.lower():
            matches.append((len(key), url))
    
    if matches:
        matches.sort(reverse=True)
        return matches[0][1]
    
    # Default
    return 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9'

def download_image(url, filename):
    """Download image with proper parameters"""
    try:
        # Add Unsplash parameters for better quality
        full_url = f"{url}?w=800&q=80&fit=crop"
        response = requests.get(full_url, timeout=15)
        
        if response.status_code == 200:
            filepath = MEDIA_DIR / filename
            with open(filepath, 'wb') as f:
                f.write(response.content)
            return filepath
        return None
    except Exception as e:
        print(f"  Error: {e}")
        return None

def main():
    products = Product.objects.all()
    print(f"\n🎨 Downloading images for {products.count()} products...\n")
    
    success = 0
    
    for i, product in enumerate(products, 1):
        print(f"[{i}/{products.count()}] {product.name}")
        
        if product.image:
            print(f"  ⏭️  Skipped (already has image)")
            continue
        
        # Find best image
        image_url = find_best_match(product.name)
        filename = f"{product.id}_{product.name[:40].replace(' ', '_')}.jpg"
        filename = "".join(c for c in filename if c.isalnum() or c in ('_', '.'))
        
        # Download
        print(f"  📥 Downloading...")
        filepath = download_image(image_url, filename)
        
        if filepath:
            from django.core.files import File
            with open(filepath, 'rb') as f:
                product.image.save(filename, File(f), save=True)
            print(f"  ✅ Success!")
            success += 1
            time.sleep(0.5)  # Be nice to Unsplash
        else:
            print(f"  ❌ Failed")
    
    print(f"\n✅ Downloaded {success} images!")
    print("🌐 Run: python manage.py runserver\n")

if __name__ == '__main__':
    main()