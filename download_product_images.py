import os
import django
import requests
from pathlib import Path
import time

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mobikart_project.settings')
django.setup()

from shop.models import Product, Category

# Create media directory
MEDIA_DIR = Path('media/products')
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

# Unsplash API - Free images (no API key needed for basic access)
# Using direct image URLs from Unsplash (royalty-free)

PRODUCT_IMAGES = {
    # FLAGSHIP SMARTPHONES
    'iPhone 15 Pro Max': 'https://images.unsplash.com/photo-1696446702183-cbd50c2e6f0f?w=800&q=80',
    'Samsung Galaxy S24 Ultra': 'https://images.unsplash.com/photo-1610945415295-d9bbf067e59c?w=800&q=80',
    'Google Pixel 8 Pro': 'https://images.unsplash.com/photo-1598327105666-5b89351aff97?w=800&q=80',
    'OnePlus 12': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=800&q=80',
    'Xiaomi 14 Ultra': 'https://images.unsplash.com/photo-1592286927505-038555b1a785?w=800&q=80',
    
    # MID-RANGE PHONES
    'Samsung Galaxy A54 5G': 'https://images.unsplash.com/photo-1585060544812-6b45742d762f?w=800&q=80',
    'Nothing Phone 2': 'https://images.unsplash.com/photo-1678652122354-eee52d7c7498?w=800&q=80',
    'Motorola Edge 40': 'https://images.unsplash.com/photo-1605236453806-6ff36851218e?w=800&q=80',
    'Realme 12 Pro+': 'https://images.unsplash.com/photo-1574944985070-8f3ebc6b79d2?w=800&q=80',
    
    # BUDGET PHONES
    'Redmi 13C': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=800&q=80',
    'Samsung Galaxy M14 5G': 'https://images.unsplash.com/photo-1580910051074-3eb694886505?w=800&q=80',
    'Poco M6 Pro': 'https://images.unsplash.com/photo-1591337676887-a217a6970a8a?w=800&q=80',
    
    # GAMING PHONES
    'ASUS ROG Phone 7': 'https://images.unsplash.com/photo-1550009158-9ebf69173e03?w=800&q=80',
    'Red Magic 9 Pro': 'https://images.unsplash.com/photo-1556656793-08538906a9f8?w=800&q=80',
    
    # FOLDABLE PHONES
    'Samsung Galaxy Z Fold5': 'https://images.unsplash.com/photo-1610945415295-d9bbf067e59c?w=800&q=80',
    'Samsung Galaxy Z Flip5': 'https://images.unsplash.com/photo-1585060544812-6b45742d762f?w=800&q=80',
    
    # TABLETS
    'iPad Air M2': 'https://images.unsplash.com/photo-1561154464-82e9adf32764?w=800&q=80',
    'Samsung Galaxy Tab S9': 'https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=800&q=80',
    
    # SMARTWATCHES
    'Apple Watch Series 9': 'https://images.unsplash.com/photo-1579586337278-3befd40fd17a?w=800&q=80',
    'Samsung Galaxy Watch6 Classic': 'https://images.unsplash.com/photo-1508685096489-7aacd43bd3b1?w=800&q=80',
    'Noise ColorFit Pro 5': 'https://images.unsplash.com/photo-1523395243481-163f8f6155ab?w=800&q=80',
    
    # AUDIO ACCESSORIES
    'AirPods Pro (2nd Gen)': 'https://images.unsplash.com/photo-1606841837239-c5a1a4a07af7?w=800&q=80',
    'Sony WH-1000XM5': 'https://images.unsplash.com/photo-1545127398-14699f92334b?w=800&q=80',
    'OnePlus Buds Pro 2': 'https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=800&q=80',
    'boAt Airdopes 141': 'https://images.unsplash.com/photo-1572536147248-ac59a8abfa4b?w=800&q=80',
    'JBL Flip 6': 'https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=800&q=80',
    
    # CHARGING ACCESSORIES
    'Anker 747 Power Bank (25600mAh)': 'https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5?w=800&q=80',
    'Anker 735 GaNPrime Charger': 'https://images.unsplash.com/photo-1591290619762-c588f5271918?w=800&q=80',
    'Belkin BoostCharge Pro 3-in-1 Wireless Charger': 'https://images.unsplash.com/photo-1591337676887-a217a6970a8a?w=800&q=80',
    'Ambrane 20000mAh Power Bank': 'https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5?w=800&q=80',
    'Apple USB-C to Lightning Cable (1m)': 'https://images.unsplash.com/photo-1583863788434-e58a36330cf0?w=800&q=80',
    
    # PHONE CASES
    'Spigen Tough Armor Case (Universal)': 'https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb?w=800&q=80',
    'Apple Silicone Case with MagSafe': 'https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb?w=800&q=80',
    'Ringke Fusion Clear Case': 'https://images.unsplash.com/photo-1600003014755-ba31aa59c4b6?w=800&q=80',
    'Leather Wallet Case': 'https://images.unsplash.com/photo-1601784551670-84743d26e2ab?w=800&q=80',
    
    # SCREEN PROTECTORS
    'Spigen Tempered Glass Screen Protector': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=800&q=80',
    'Whitestone Dome Glass': 'https://images.unsplash.com/photo-1585060544812-6b45742d762f?w=800&q=80',
    'Matte Anti-Glare Screen Guard': 'https://images.unsplash.com/photo-1574944985070-8f3ebc6b79d2?w=800&q=80',
    
    # MOBILE PHOTOGRAPHY
    'DJI Osmo Mobile 6': 'https://images.unsplash.com/photo-1617055883976-c7e4c88a339b?w=800&q=80',
    'Moment Wide Lens': 'https://images.unsplash.com/photo-1502920917128-1aa500764cbd?w=800&q=80',
    'Phone Tripod with Remote': 'https://images.unsplash.com/photo-1606988890761-9f0f5a436953?w=800&q=80',
    'Ring Light with Stand': 'https://images.unsplash.com/photo-1516975080664-ed2fc6a32937?w=800&q=80',
}

# Generic fallback images by category
CATEGORY_FALLBACKS = {
    'smartphone': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=800&q=80',
    'phone': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=800&q=80',
    'tablet': 'https://images.unsplash.com/photo-1561154464-82e9adf32764?w=800&q=80',
    'watch': 'https://images.unsplash.com/photo-1579586337278-3befd40fd17a?w=800&q=80',
    'audio': 'https://images.unsplash.com/photo-1545127398-14699f92334b?w=800&q=80',
    'charging': 'https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5?w=800&q=80',
    'case': 'https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb?w=800&q=80',
    'screen': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=800&q=80',
    'photography': 'https://images.unsplash.com/photo-1502920917128-1aa500764cbd?w=800&q=80',
    'gaming': 'https://images.unsplash.com/photo-1550009158-9ebf69173e03?w=800&q=80',
    'foldable': 'https://images.unsplash.com/photo-1610945415295-d9bbf067e59c?w=800&q=80',
}

def download_image(url, filename):
    """Download image from URL and save to media folder"""
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            filepath = MEDIA_DIR / filename
            with open(filepath, 'wb') as f:
                f.write(response.content)
            return filepath
        else:
            print(f"  ❌ Failed to download: {response.status_code}")
            return None
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return None

def get_image_url_for_product(product):
    """Get appropriate image URL for a product"""
    
    # Check exact match
    if product.name in PRODUCT_IMAGES:
        return PRODUCT_IMAGES[product.name]
    
    # Check partial match in product name
    for product_name, url in PRODUCT_IMAGES.items():
        if product_name.lower() in product.name.lower():
            return url
    
    # Use category fallback
    category_lower = product.category.name.lower()
    for key, url in CATEGORY_FALLBACKS.items():
        if key in category_lower:
            return url
    
    # Default fallback
    return CATEGORY_FALLBACKS['smartphone']

def main():
    products = Product.objects.all()
    total = products.count()
    
    print(f"\n{'='*60}")
    print(f"🎨 MOBIKART - Product Image Downloader")
    print(f"{'='*60}\n")
    print(f"Found {total} products to process\n")
    
    downloaded = 0
    skipped = 0
    failed = 0
    
    for i, product in enumerate(products, 1):
        print(f"[{i}/{total}] {product.name}")
        
        # Skip if already has image
        if product.image:
            print(f"  ⏭️  Already has image: {product.image.name}")
            skipped += 1
            continue
        
        # Get image URL
        image_url = get_image_url_for_product(product)
        
        # Create filename
        filename = f"{product.id}_{product.name[:50].replace(' ', '_').lower()}.jpg"
        filename = "".join(c for c in filename if c.isalnum() or c in ('_', '.', '-'))
        
        # Download image
        print(f"  📥 Downloading from Unsplash...")
        filepath = download_image(image_url, filename)
        
        if filepath:
            # Assign to product
            from django.core.files import File
            with open(filepath, 'rb') as f:
                product.image.save(filename, File(f), save=True)
            print(f"  ✅ Saved: {filename}")
            downloaded += 1
            
            # Small delay to be respectful to the API
            time.sleep(0.5)
        else:
            print(f"  ❌ Failed to download image")
            failed += 1
        
        print()
    
    print(f"\n{'='*60}")
    print(f"📊 SUMMARY")
    print(f"{'='*60}")
    print(f"✅ Downloaded: {downloaded}")
    print(f"⏭️  Skipped: {skipped}")
    print(f"❌ Failed: {failed}")
    print(f"📦 Total: {total}")
    print(f"{'='*60}\n")
    
    if downloaded > 0:
        print("🎉 Success! All images have been downloaded and assigned.")
        print("🌐 Start the server to see your products with images:")
        print("   python manage.py runserver")
        print()

if __name__ == '__main__':
    main()