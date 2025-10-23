import os
import django
import requests
from pathlib import Path

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mobikart_project.settings')
django.setup()

from shop.models import Product
from django.core.files import File
from io import BytesIO

def create_placeholder(product):
    """Create a colored placeholder image"""
    from PIL import Image, ImageDraw, ImageFont
    
    # Create image
    img = Image.new('RGB', (800, 800), color='#667eea')
    draw = ImageDraw.Draw(img)
    
    # Add text
    text = product.name[:20]
    draw.text((400, 400), text, fill='white', anchor='mm')
    
    # Save to BytesIO
    buffer = BytesIO()
    img.save(buffer, format='JPEG')
    buffer.seek(0)
    
    return buffer

# Apply to all products
for product in Product.objects.filter(image=''):
    buffer = create_placeholder(product)
    filename = f"{product.id}_placeholder.jpg"
    product.image.save(filename, File(buffer), save=True)
    print(f"✅ {product.name}")

print("\n✅ All products now have placeholder images!")