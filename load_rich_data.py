import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mobikart_project.settings')
django.setup()

from django.contrib.auth.models import User
from shop.models import Category, Product, UserProfile
from django.core.files import File
from pathlib import Path

# Clear existing data (optional - comment out if you want to keep existing data)
print("Clearing existing data...")
Product.objects.all().delete()
Category.objects.all().delete()

# Create Categories
print("Creating categories...")
categories_data = [
    {'name': 'Flagship Smartphones', 'description': 'Premium flagship phones from top brands'},
    {'name': 'Mid-Range Phones', 'description': 'Best value for money smartphones'},
    {'name': 'Budget Phones', 'description': 'Affordable smartphones for everyone'},
    {'name': 'Gaming Phones', 'description': 'High-performance gaming smartphones'},
    {'name': 'Foldable Phones', 'description': 'Latest foldable technology'},
    {'name': 'Tablets', 'description': 'Tablets and iPads for work and entertainment'},
    {'name': 'Smartwatches', 'description': 'Smart wearables and fitness trackers'},
    {'name': 'Audio Accessories', 'description': 'Earbuds, headphones and speakers'},
    {'name': 'Charging Accessories', 'description': 'Chargers, power banks and cables'},
    {'name': 'Phone Cases', 'description': 'Protective cases and covers'},
    {'name': 'Screen Protectors', 'description': 'Tempered glass and screen guards'},
    {'name': 'Mobile Photography', 'description': 'Camera accessories and gimbals'},
]

categories = {}
for cat_data in categories_data:
    cat, created = Category.objects.get_or_create(
        name=cat_data['name'],
        defaults={'description': cat_data['description']}
    )
    categories[cat_data['name']] = cat
    print(f"  ✓ {cat_data['name']}")

# Create Products with detailed data
print("\nCreating products...")

products_data = [
    # FLAGSHIP SMARTPHONES
    {
        'name': 'iPhone 15 Pro Max',
        'category': 'Flagship Smartphones',
        'brand': 'Apple',
        'price': 159900,
        'description': 'The ultimate iPhone with titanium design, A17 Pro chip, and advanced camera system. Experience the power of Apple\'s most advanced smartphone.',
        'specifications': '''6.7-inch Super Retina XDR display with ProMotion
A17 Pro chip with 6-core GPU
48MP Main | 12MP Ultra Wide | 12MP Telephoto (5x optical zoom)
Titanium design with textured matte glass
Action button for quick shortcuts
USB-C with USB 3 support
All-day battery life with up to 29 hours video playback
5G capable
iOS 17 with latest features
Face ID
Ceramic Shield front
IP68 water resistance''',
        'stock': 45,
    },
    {
        'name': 'Samsung Galaxy S24 Ultra',
        'category': 'Flagship Smartphones',
        'brand': 'Samsung',
        'price': 129999,
        'description': 'Samsung\'s most powerful flagship with S Pen, incredible camera zoom, and Galaxy AI features. Built for those who demand the best.',
        'specifications': '''6.8-inch Dynamic AMOLED 2X display (3120 x 1440)
Qualcomm Snapdragon 8 Gen 3
200MP Wide | 50MP Periscope | 12MP Ultra Wide | 10MP Telephoto
12GB RAM | 256GB Storage
S Pen included with improved latency
5000mAh battery with 45W fast charging
Galaxy AI features
120Hz adaptive refresh rate
Gorilla Armor protection
IP68 rated
5G connectivity''',
        'stock': 38,
    },
    {
        'name': 'Google Pixel 8 Pro',
        'category': 'Flagship Smartphones',
        'brand': 'Google',
        'price': 106999,
        'description': 'Google\'s smartest phone with incredible AI photography, pure Android experience, and the powerful Google Tensor G3 chip.',
        'specifications': '''6.7-inch LTPO OLED display (2992 x 1344)
Google Tensor G3 chip
50MP Wide | 48MP Ultra Wide | 48MP Telephoto (5x optical)
12GB RAM | 128GB Storage
Magic Eraser and Best Take AI features
5050mAh battery with 30W charging
7 years of OS updates
120Hz smooth display
Temperature sensor
Pure Android 14
Titan M2 security
IP68 water resistance''',
        'stock': 30,
    },
    {
        'name': 'OnePlus 12',
        'category': 'Flagship Smartphones',
        'brand': 'OnePlus',
        'price': 64999,
        'description': 'Flagship killer returns with Snapdragon 8 Gen 3, blazing fast charging, and Hasselblad camera system.',
        'specifications': '''6.82-inch AMOLED LTPO display (3168 x 1440)
Snapdragon 8 Gen 3
50MP Sony LYT-808 | 48MP Ultra Wide | 64MP Periscope
16GB RAM | 512GB Storage
5400mAh battery with 100W SuperVOOC
50W wireless charging
Hasselblad Color Calibration
120Hz ProXDR display
OxygenOS 14
Dolby Atmos stereo speakers
5G support''',
        'stock': 50,
    },
    {
        'name': 'Xiaomi 14 Ultra',
        'category': 'Flagship Smartphones',
        'brand': 'Xiaomi',
        'price': 89999,
        'description': 'Photography powerhouse with Leica optics, variable aperture, and professional-grade camera features.',
        'specifications': '''6.73-inch AMOLED LTPO display
Snapdragon 8 Gen 3
50MP Leica quad camera with variable aperture
16GB RAM | 512GB Storage
5000mAh with 90W HyperCharge
80W wireless charging
Leica Summilux lenses
Photography Kit compatible
IP68 rating
120Hz display
HyperOS
Dolby Vision''',
        'stock': 25,
    },
    
    # MID-RANGE PHONES
    {
        'name': 'Samsung Galaxy A54 5G',
        'category': 'Mid-Range Phones',
        'brand': 'Samsung',
        'price': 38999,
        'description': 'Awesome mid-range phone with flagship features including 5G, 120Hz display, and IP67 rating.',
        'specifications': '''6.4-inch Super AMOLED (2340 x 1080)
Exynos 1380
50MP OIS | 12MP Ultra Wide | 5MP Macro
8GB RAM | 256GB Storage
5000mAh battery with 25W charging
120Hz refresh rate
IP67 water resistance
One UI 6
Gorilla Glass 5
5G connectivity''',
        'stock': 60,
    },
    {
        'name': 'Nothing Phone 2',
        'category': 'Mid-Range Phones',
        'brand': 'Nothing',
        'price': 44999,
        'description': 'Unique transparent design with Glyph Interface, powerful performance, and clean Nothing OS experience.',
        'specifications': '''6.7-inch LTPO AMOLED (2412 x 1080)
Snapdragon 8+ Gen 1
50MP Main | 50MP Ultra Wide
12GB RAM | 256GB Storage
Glyph Interface LED system
4700mAh with 45W charging
15W wireless charging
Nothing OS 2.5
120Hz adaptive display
IP54 rated''',
        'stock': 40,
    },
    {
        'name': 'Motorola Edge 40',
        'category': 'Mid-Range Phones',
        'brand': 'Motorola',
        'price': 29999,
        'description': 'Sleek curved display phone with clean Android, good cameras, and fast charging in a premium design.',
        'specifications': '''6.55-inch pOLED curved display
MediaTek Dimensity 8020
50MP OIS | 13MP Ultra Wide
8GB RAM | 256GB Storage
4400mAh with 68W TurboPower
IP68 water resistance
144Hz refresh rate
Stock Android 13
Dolby Atmos
5G support''',
        'stock': 55,
    },
    {
        'name': 'Realme 12 Pro+',
        'category': 'Mid-Range Phones',
        'brand': 'Realme',
        'price': 33999,
        'description': 'Camera-focused mid-ranger with periscope zoom, premium vegan leather design, and fast performance.',
        'specifications': '''6.7-inch AMOLED curved display
Snapdragon 7s Gen 2
50MP Sony IMX890 | 8MP Ultra Wide | 64MP Periscope (3x)
12GB RAM | 256GB Storage
5000mAh with 67W SuperVOOC
120Hz refresh rate
Vegan leather back
Realme UI 5.0
In-display fingerprint
5G ready''',
        'stock': 70,
    },
    
    # BUDGET PHONES
    {
        'name': 'Redmi 13C',
        'category': 'Budget Phones',
        'brand': 'Xiaomi',
        'price': 9999,
        'description': 'Best value smartphone with large battery, decent performance, and essential features for everyone.',
        'specifications': '''6.74-inch HD+ display (1600 x 720)
MediaTek Helio G85
50MP AI dual camera
6GB RAM | 128GB Storage
5000mAh battery with 18W charging
90Hz refresh rate
Side fingerprint sensor
MIUI 14
Expandable storage up to 1TB
Dual SIM''',
        'stock': 100,
    },
    {
        'name': 'Samsung Galaxy M14 5G',
        'category': 'Budget Phones',
        'brand': 'Samsung',
        'price': 13990,
        'description': 'Affordable 5G phone with monster battery, smooth display, and Samsung\'s reliable experience.',
        'specifications': '''6.6-inch LCD FHD+ (2408 x 1080)
Exynos 1330 5G
50MP triple camera
6GB RAM | 128GB Storage
6000mAh mega battery
PLS LCD 90Hz display
One UI Core 5
5G connectivity
Side fingerprint
Expandable storage''',
        'stock': 85,
    },
    {
        'name': 'Poco M6 Pro',
        'category': 'Budget Phones',
        'brand': 'Poco',
        'price': 12999,
        'description': 'Power-packed budget phone with 120Hz AMOLED display, fast charging, and impressive performance.',
        'specifications': '''6.67-inch AMOLED (2400 x 1080)
MediaTek Helio G99 Ultra
64MP AI triple camera
8GB RAM | 256GB Storage
5000mAh with 67W fast charging
120Hz flow display
MIUI 14 for POCO
IR blaster
Dual stereo speakers
Side fingerprint''',
        'stock': 90,
    },
    
    # GAMING PHONES
    {
        'name': 'ASUS ROG Phone 7',
        'category': 'Gaming Phones',
        'brand': 'ASUS',
        'price': 79999,
        'description': 'Ultimate gaming smartphone with Snapdragon 8 Gen 2, advanced cooling, and gaming triggers.',
        'specifications': '''6.78-inch AMOLED (2448 x 1080)
Snapdragon 8 Gen 2
50MP triple camera system
16GB RAM | 512GB Storage
6000mAh with 65W HyperCharge
GameCool 7 cooling system
AirTrigger 7 touch sensors
165Hz refresh rate
Front-facing stereo speakers
ROG Gaming UI
Aura RGB lighting''',
        'stock': 20,
    },
    {
        'name': 'Red Magic 9 Pro',
        'category': 'Gaming Phones',
        'brand': 'Nubia',
        'price': 54999,
        'description': 'Gaming beast with built-in cooling fan, shoulder triggers, and insane 120W fast charging.',
        'specifications': '''6.8-inch AMOLED (2480 x 1116)
Snapdragon 8 Gen 3
50MP main camera
12GB RAM | 256GB Storage
6500mAh with 120W fast charging
ICE 13.0 cooling fan
520Hz shoulder triggers
120Hz refresh rate
Under-display camera
RedMagic OS 9.0
RGB lighting effects''',
        'stock': 30,
    },
    
    # FOLDABLE PHONES
    {
        'name': 'Samsung Galaxy Z Fold5',
        'category': 'Foldable Phones',
        'brand': 'Samsung',
        'price': 154999,
        'description': 'Premium foldable tablet-phone with S Pen support, multitasking powerhouse with dual screens.',
        'specifications': '''Main: 7.6-inch QXGA+ AMOLED
Cover: 6.2-inch HD+ AMOLED
Snapdragon 8 Gen 2 for Galaxy
50MP triple camera with OIS
12GB RAM | 512GB Storage
4400mAh dual battery
S Pen support (sold separately)
Flex Mode
IPX8 water resistance
Armor aluminum frame
One UI 6 with multitasking''',
        'stock': 15,
    },
    {
        'name': 'Samsung Galaxy Z Flip5',
        'category': 'Foldable Phones',
        'brand': 'Samsung',
        'price': 99999,
        'description': 'Stylish flip phone with large cover screen, compact design, and flagship performance.',
        'specifications': '''Main: 6.7-inch FHD+ AMOLED
Cover: 3.4-inch Super AMOLED
Snapdragon 8 Gen 2
12MP dual camera
8GB RAM | 256GB Storage
3700mAh battery
Flex Mode for hands-free
IPX8 rating
Compact foldable design
Customizable cover screen
One UI 6''',
        'stock': 25,
    },
    
    # TABLETS
    {
        'name': 'iPad Air M2',
        'category': 'Tablets',
        'brand': 'Apple',
        'price': 59900,
        'description': 'Powerful tablet with M2 chip, Apple Pencil Pro support, perfect for creativity and productivity.',
        'specifications': '''11-inch Liquid Retina display
Apple M2 chip
12MP Wide camera
8GB RAM | 128GB Storage
All-day battery life
Apple Pencil Pro support
Magic Keyboard compatible
Touch ID
iPadOS 17
USB-C port
Wi-Fi 6E''',
        'stock': 35,
    },
    {
        'name': 'Samsung Galaxy Tab S9',
        'category': 'Tablets',
        'brand': 'Samsung',
        'price': 74999,
        'description': 'Premium Android tablet with S Pen included, Dynamic AMOLED display, and DeX mode for desktop experience.',
        'specifications': '''11-inch Dynamic AMOLED 2X
Snapdragon 8 Gen 2
13MP + 8MP ultra wide cameras
8GB RAM | 128GB Storage
8000mAh battery
S Pen included
IP68 water resistance
120Hz refresh rate
Samsung DeX
Vision Booster
One UI 6 for tablets''',
        'stock': 28,
    },
    
    # SMARTWATCHES
    {
        'name': 'Apple Watch Series 9',
        'category': 'Smartwatches',
        'brand': 'Apple',
        'price': 41900,
        'description': 'Most advanced Apple Watch with new S9 chip, Double Tap gesture, and comprehensive health tracking.',
        'specifications': '''45mm Always-On Retina display
S9 SiP chip
Double Tap gesture control
Advanced health sensors
ECG and Blood Oxygen
Sleep tracking
Crash Detection
Water resistant 50m
watchOS 10
18 hours battery
Fast charging''',
        'stock': 50,
    },
    {
        'name': 'Samsung Galaxy Watch6 Classic',
        'category': 'Smartwatches',
        'brand': 'Samsung',
        'price': 34999,
        'description': 'Classic smartwatch with rotating bezel, advanced health tracking, and Wear OS ecosystem.',
        'specifications': '''1.5-inch Super AMOLED (480 x 480)
Exynos W930
Rotating bezel navigation
Advanced sleep coaching
Body composition analysis
ECG and Blood Pressure
5ATM + IP68 water resistant
Wear OS powered by Samsung
40 hours battery life
Wireless charging''',
        'stock': 40,
    },
    {
        'name': 'Noise ColorFit Pro 5',
        'category': 'Smartwatches',
        'brand': 'Noise',
        'price': 3999,
        'description': 'Affordable smartwatch with AMOLED display, comprehensive health tracking, and long battery life.',
        'specifications': '''1.85-inch AMOLED display
Bluetooth calling
100+ sports modes
24/7 heart rate monitoring
SpO2 tracking
Sleep monitoring
IP68 water resistant
10 days battery life
100+ watch faces
Smart notifications''',
        'stock': 120,
    },
    
    # AUDIO ACCESSORIES
    {
        'name': 'AirPods Pro (2nd Gen)',
        'category': 'Audio Accessories',
        'brand': 'Apple',
        'price': 26900,
        'description': 'Premium wireless earbuds with adaptive audio, active noise cancellation, and spatial audio.',
        'specifications': '''Active Noise Cancellation
Adaptive Audio
Transparency mode
Spatial Audio with head tracking
H2 chip for better sound
6 hours listening time (ANC on)
30 hours with charging case
MagSafe and wireless charging
IPX4 sweat and water resistant
Touch control''',
        'stock': 60,
    },
    {
        'name': 'Sony WH-1000XM5',
        'category': 'Audio Accessories',
        'brand': 'Sony',
        'price': 29990,
        'description': 'Industry-leading noise canceling headphones with exceptional sound quality and comfort.',
        'specifications': '''Industry-leading noise cancellation
8 microphones for clear calls
30mm driver units
LDAC and DSEE Extreme
30 hours battery life
Quick charge (3min = 3hrs)
Multipoint connection
Speak-to-Chat
Google Assistant / Alexa
Premium comfort design''',
        'stock': 45,
    },
    {
        'name': 'OnePlus Buds Pro 2',
        'category': 'Audio Accessories',
        'brand': 'OnePlus',
        'price': 11999,
        'description': 'Flagship earbuds with spatial audio, smart ANC, and co-created with Dynaudio.',
        'specifications': '''Adaptive Noise Cancellation up to 48dB
11mm + 6mm dual drivers
Dynaudio tuning
Spatial Audio
6 hours playback (ANC on)
39 hours with case
Fast charging
IP55 rating
Bluetooth 5.3
Golden Sound customization''',
        'stock': 70,
    },
    {
        'name': 'boAt Airdopes 141',
        'category': 'Audio Accessories',
        'brand': 'boAt',
        'price': 1299,
        'description': 'Budget-friendly TWS earbuds with good sound, long battery life, and IPX4 rating.',
        'specifications': '''8mm drivers
ENx technology for clear calls
42 hours total playback
ASAP charge (10min = 180min)
IPX4 water resistant
Bluetooth 5.1
Voice assistant support
Instant Connect
Type-C charging
Lightweight design''',
        'stock': 150,
    },
    {
        'name': 'JBL Flip 6',
        'category': 'Audio Accessories',
        'brand': 'JBL',
        'price': 11999,
        'description': 'Portable Bluetooth speaker with powerful sound, waterproof design, and 12-hour playtime.',
        'specifications': '''2-way speaker system
JBL Original Pro Sound
12 hours of playtime
IP67 waterproof and dustproof
PartyBoost for speaker pairing
Wireless Bluetooth streaming
Bold JBL design
Eco-friendly packaging
USB-C charging
Available in multiple colors''',
        'stock': 55,
    },
    
    # CHARGING ACCESSORIES
    {
        'name': 'Anker 747 Power Bank (25600mAh)',
        'category': 'Charging Accessories',
        'brand': 'Anker',
        'price': 18999,
        'description': 'Ultra-high capacity power bank with 140W output, can charge laptops and multiple devices.',
        'specifications': '''25600mAh capacity
140W Max output
Charge laptop + phone simultaneously
Smart display showing battery %
2x USB-C + 1x USB-A ports
Pass-through charging
Airlines approved
Fast recharge in 1.5 hours
Multi-protect safety system
Premium build quality''',
        'stock': 35,
    },
    {
        'name': 'Anker 735 GaNPrime Charger',
        'category': 'Charging Accessories',
        'brand': 'Anker',
        'price': 5999,
        'description': 'Compact 65W 3-port charger using GaN technology, perfect for travel with foldable plug.',
        'specifications': '''65W total output
GaN technology (smaller size)
2x USB-C + 1x USB-A
Charge 3 devices simultaneously
Foldable plug
PowerIQ 4.0 technology
ActiveShield 2.0 protection
Laptop, phone, tablet compatible
Universal compatibility
Travel-friendly design''',
        'stock': 80,
    },
    {
        'name': 'Belkin BoostCharge Pro 3-in-1 Wireless Charger',
        'category': 'Charging Accessories',
        'brand': 'Belkin',
        'price': 14999,
        'description': 'Premium wireless charging stand for iPhone, Apple Watch, and AirPods simultaneously.',
        'specifications': '''15W iPhone fast wireless charging
Apple Watch fast charging
AirPods charging spot
MagSafe compatible
Official Apple certification
LED indicator lights
Non-slip base
Premium matte finish
Includes power adapter
Cable management''',
        'stock': 40,
    },
    {
        'name': 'Ambrane 20000mAh Power Bank',
        'category': 'Charging Accessories',
        'brand': 'Ambrane',
        'price': 1499,
        'description': 'Affordable high-capacity power bank with dual output, perfect for daily use and travel.',
        'specifications': '''20000mAh Li-Polymer battery
Dual USB output
2.1A fast charging
LED power indicator
Smart IC protection
Compatible with all smartphones
Lightweight and portable
Micro USB + Type-C input
1 year warranty
Multi-layer protection''',
        'stock': 100,
    },
    {
        'name': 'Apple USB-C to Lightning Cable (1m)',
        'category': 'Charging Accessories',
        'brand': 'Apple',
        'price': 1900,
        'description': 'Official Apple cable for fast charging and data transfer, MFi certified.',
        'specifications': '''USB-C to Lightning
1 meter length
Fast charging support
MFi certified
Durable design
Compatible with iPhone
Compatible with iPad
Data transfer support
Premium quality
Official Apple product''',
        'stock': 200,
    },
    
    # PHONE CASES
    {
        'name': 'Spigen Tough Armor Case (Universal)',
        'category': 'Phone Cases',
        'brand': 'Spigen',
        'price': 1499,
        'description': 'Military-grade drop protection with dual-layer design and kickstand feature.',
        'specifications': '''Dual-layer protection
Air Cushion Technology
Built-in kickstand
Raised bezels
Precise cutouts
Wireless charging compatible
Military-grade certified
Tactile buttons
Slim profile
Premium matte finish''',
        'stock': 150,
    },
    {
        'name': 'Apple Silicone Case with MagSafe',
        'category': 'Phone Cases',
        'brand': 'Apple',
        'price': 4900,
        'description': 'Official Apple silicone case with MagSafe, soft-touch finish and perfect fit.',
        'specifications': '''MagSafe compatible
Soft silicone exterior
Microfiber lining
Perfect fit
Wireless charging ready
Raised edges for screen protection
Available in multiple colors
Premium feel
Easy to install
Official Apple product''',
        'stock': 100,
    },
    {
        'name': 'Ringke Fusion Clear Case',
        'category': 'Phone Cases',
        'brand': 'Ringke',
        'price': 899,
        'description': 'Crystal clear case to show off your phone design with military-grade protection.',
        'specifications': '''Crystal clear PC back
Soft TPU bumper
Military-grade drop tested
Anti-yellowing coating
Raised bezels
Precise cutouts
Wireless charging compatible
Slim and lightweight
Dust-free installation
1-year warranty''',
        'stock': 180,
    },
    {
        'name': 'Leather Wallet Case',
        'category': 'Phone Cases',
        'brand': 'Generic',
        'price': 699,
        'description': 'Functional wallet case with card slots, kickstand, and full protection.',
        'specifications': '''Premium PU leather
3 card slots + cash pocket
Built-in kickstand
Magnetic clasp
Full body protection
Soft TPU inner shell
Precise cutouts
Shockproof design
Available in multiple colors
Slim wallet design''',
        'stock': 120,
    },
    
    # // SCREEN PROTECTORS
    {
        'name': 'Spigen Tempered Glass Screen Protector',
        'category': 'Screen Protectors',
        'brand': 'Spigen',
        'price': 799,
        'description': 'Premium tempered glass with 9H hardness, easy installation kit included.',
        'specifications': '''9H hardness rating
99.9% HD clarity
Case-friendly design
Oleophobic coating
Easy installation kit
Bubble-free adhesive
Ultra-thin 0.33mm
Touch sensitive
Edge-to-edge protection
2-pack included''',
        'stock': 250,
    },
    {
        'name': 'Whitestone Dome Glass',
        'category': 'Screen Protectors',
        'brand': 'Whitestone',
        'price': 3499,
        'description': 'Premium liquid UV screen protector with full adhesive for curved displays.',
        'specifications': '''UV liquid installation
Full adhesive coverage
100% touch sensitivity
Case compatible
9H tempered glass
Fingerprint sensor compatible
Bubble-free application
Premium installation kit
Full edge coverage
Lifetime warranty''',
        'stock': 60,
    },
    {
        'name': 'Matte Anti-Glare Screen Guard',
        'category': 'Screen Protectors',
        'brand': 'Generic',
        'price': 299,
        'description': 'Affordable matte screen protector to reduce glare and fingerprints.',
        'specifications': '''Anti-glare matte finish
Reduces fingerprints
Scratch resistant
Easy bubble-free installation
Ultra-thin design
Touch responsive
Cutouts for camera and sensors
Residue-free removal
3-pack included
Universal sizes available''',
        'stock': 300,
    },
    
    # MOBILE PHOTOGRAPHY
    {
        'name': 'DJI Osmo Mobile 6',
        'category': 'Mobile Photography',
        'brand': 'DJI',
        'price': 15999,
        'description': 'Professional smartphone gimbal for stable videos, time-lapse, and creative shots.',
        'specifications': '''3-axis motorized gimbal
Built-in extension rod
Magnetic phone clamp
ActiveTrack 6.0
DynamicZoom
Timelapse and Hyperlapse
6.4 hours battery life
Portable foldable design
Gesture control
Bluetooth 5.2''',
        'stock': 35,
    },
    {
        'name': 'Moment Wide Lens',
        'category': 'Mobile Photography',
        'brand': 'Moment',
        'price': 8999,
        'description': 'Professional-grade wide-angle lens attachment for smartphone photography.',
        'specifications': '''Wide-angle optics
Professional glass elements
Bayonet mount system
Compatible with Moment case
Edge-to-edge sharpness
Minimal distortion
Portable design
Premium build quality
Lens cap included
Carry pouch''',
        'stock': 25,
    },
    {
        'name': 'Phone Tripod with Remote',
        'category': 'Mobile Photography',
        'brand': 'Generic',
        'price': 1299,
        'description': 'Flexible tripod with Bluetooth remote for photography, vlogging, and selfies.',
        'specifications': '''Flexible gorilla legs
Bluetooth remote shutter
Phone holder included
360° rotation
Compact and lightweight
Cold shoe mount
Universal compatibility
Wireless range 10m
Rechargeable remote
Carry bag included''',
        'stock': 90,
    },
    {
        'name': 'Ring Light with Stand',
        'category': 'Mobile Photography',
        'brand': 'Generic',
        'price': 1999,
        'description': 'Professional ring light for perfect lighting in videos, photos, and live streams.',
        'specifications': '''10-inch LED ring light
3 color modes (warm/natural/white)
10 brightness levels
Adjustable tripod stand (5.5ft)
Phone holder included
USB powered
Dimmable controls
360° rotation
Lightweight and portable
Perfect for content creators''',
        'stock': 75,
    },
]

# Create products
for prod_data in products_data:
    category_name = prod_data.pop('category')
    prod_data['category'] = categories[category_name]
    
    product, created = Product.objects.get_or_create(
        name=prod_data['name'],
        defaults=prod_data
    )
    if created:
        print(f"  ✓ {prod_data['name']} - ₹{prod_data['price']}")

# Create sample users (optional)
print("\nCreating sample users...")
sample_users = [
    {'username': 'demo_user', 'email': 'demo@mobikart.com', 'password': 'demo1234'},
    {'username': 'john_doe', 'email': 'john@example.com', 'password': 'john1234'},
    {'username': 'jane_smith', 'email': 'jane@example.com', 'password': 'jane1234'},
]

for user_data in sample_users:
    if not User.objects.filter(username=user_data['username']).exists():
        user = User.objects.create_user(
            username=user_data['username'],
            email=user_data['email'],
            password=user_data['password']
        )
        UserProfile.objects.create(
            user=user,
            phone='9876543210',
            address='123 Sample Street',
            city='Mumbai',
            state='Maharashtra',
            pincode='400001'
        )
        print(f"  ✓ {user_data['username']} (password: {user_data['password']})")

print("\n" + "="*50)
print("✅ Database loaded successfully!")
print("="*50)
print(f"\nTotal Categories: {Category.objects.count()}")
print(f"Total Products: {Product.objects.count()}")
print(f"Total Users: {User.objects.count()}")
print("\n📱 Sample Login Credentials:")
print("  Username: demo_user")
print("  Password: demo1234")
print("\n🔗 Admin Panel: http://127.0.0.1:8000/admin/")
print("🔗 Website: http://127.0.0.1:8000/")
print("="*50)