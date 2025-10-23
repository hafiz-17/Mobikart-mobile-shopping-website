from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Sum
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import stripe
import uuid
from .models import *
from .utils import generate_invoice_pdf

stripe.api_key = settings.STRIPE_SECRET_KEY

# Home & Product Views
def home(request):
    products = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
    categories = Category.objects.all()
    return render(request, 'shop/home.html', {
        'products': products,
        'categories': categories
    })

def product_list(request):
    # Start with all active products
    products = Product.objects.filter(is_active=True)
    categories = Category.objects.all()
    
    # Get filter parameters
    category_id = request.GET.get('category', '')
    search_query = request.GET.get('search', '')
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    
    # Debug: Print what we received
    print(f"=== PRODUCT FILTER DEBUG ===")
    print(f"Category ID: '{category_id}'")
    print(f"Search Query: '{search_query}'")
    print(f"Min Price: '{min_price}'")
    print(f"Max Price: '{max_price}'")
    print(f"Products before filter: {products.count()}")
    
    # Apply category filter
    if category_id:
        try:
            products = products.filter(category_id=int(category_id))
            print(f"After category filter: {products.count()}")
        except ValueError:
            print(f"Invalid category ID: {category_id}")
    
    # Apply search filter
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | 
            Q(brand__icontains=search_query) |
            Q(description__icontains=search_query)
        )
        print(f"After search filter: {products.count()}")
    
    # Apply price filters
    if min_price:
        try:
            products = products.filter(price__gte=float(min_price))
            print(f"After min price filter: {products.count()}")
        except ValueError:
            print(f"Invalid min price: {min_price}")
    
    if max_price:
        try:
            products = products.filter(price__lte=float(max_price))
            print(f"After max price filter: {products.count()}")
        except ValueError:
            print(f"Invalid max price: {max_price}")
    
    print(f"Final product count: {products.count()}")
    print(f"===========================\n")
    
    context = {
        'products': products,
        'categories': categories,
        'selected_category': category_id,
        'search_query': search_query,
        'min_price': min_price,
        'max_price': max_price,
    }
    
    return render(request, 'shop/product_list.html', context)

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    related_products = Product.objects.filter(
        category=product.category, 
        is_active=True
    ).exclude(pk=pk)[:4]
    
    return render(request, 'shop/product_detail.html', {
        'product': product,
        'related_products': related_products
    })

# Authentication Views
def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        password2 = request.POST['password2']
        
        if password == password2:
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Username already exists')
            elif User.objects.filter(email=email).exists():
                messages.error(request, 'Email already exists')
            else:
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password
                )
                UserProfile.objects.create(user=user)
                messages.success(request, 'Account created successfully! Please login.')
                return redirect('login')
        else:
            messages.error(request, 'Passwords do not match')
    
    return render(request, 'shop/register.html')

def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, 'Logged in successfully!')
            return redirect('home')
        else:
            messages.error(request, 'Invalid credentials')
    
    return render(request, 'shop/login.html')

def user_logout(request):
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('home')

# Cart Views
@login_required
def cart_view(request):
    cart_items = Cart.objects.filter(user=request.user)
    total = sum(item.subtotal for item in cart_items)
    
    return render(request, 'shop/cart.html', {
        'cart_items': cart_items,
        'total': total
    })

@login_required
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    
    if product.stock > 0:
        cart_item, created = Cart.objects.get_or_create(
            user=request.user,
            product=product
        )
        
        if not created:
            if cart_item.quantity < product.stock:
                cart_item.quantity += 1
                cart_item.save()
                messages.success(request, 'Quantity updated in cart')
            else:
                messages.warning(request, 'Cannot add more than available stock')
        else:
            messages.success(request, 'Product added to cart')
    else:
        messages.error(request, 'Product out of stock')
    
    return redirect('cart')

@login_required
def update_cart(request, pk):
    """Update cart item quantity"""
    cart_item = get_object_or_404(Cart, pk=pk, user=request.user)
    
    if request.method == 'POST':
        # Get action from button or quantity from input
        action = request.POST.get('action')
        new_quantity = request.POST.get('quantity')
        
        if action == 'increase':
            if cart_item.quantity < cart_item.product.stock:
                cart_item.quantity += 1
                cart_item.save()
                messages.success(request, 'Quantity updated')
            else:
                messages.warning(request, f'Cannot exceed available stock ({cart_item.product.stock})')
        
        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
                messages.success(request, 'Quantity updated')
            else:
                messages.warning(request, 'Minimum quantity is 1')
        
        elif new_quantity:
            # Direct quantity input
            try:
                qty = int(new_quantity)
                if qty > 0 and qty <= cart_item.product.stock:
                    cart_item.quantity = qty
                    cart_item.save()
                    messages.success(request, f'Quantity updated to {qty}')
                elif qty > cart_item.product.stock:
                    messages.error(request, f'Only {cart_item.product.stock} units available')
                else:
                    messages.error(request, 'Quantity must be at least 1')
            except ValueError:
                messages.error(request, 'Invalid quantity')
    
    
    return redirect('cart')
@login_required
def remove_from_cart(request, pk):
    """Remove item from cart"""
    if request.method == 'POST':
        cart_item = get_object_or_404(Cart, pk=pk, user=request.user)
        product_name = cart_item.product.name
        cart_item.delete()
        messages.success(request, f'{product_name} removed from cart')
    return redirect('cart')
# Checkout & Payment
@login_required
def checkout(request):
    cart_items = Cart.objects.filter(user=request.user)
    
    if not cart_items:
        messages.warning(request, 'Your cart is empty')
        return redirect('cart')
    
    total = sum(item.subtotal for item in cart_items)
    
    try:
        profile = request.user.userprofile
    except:
        profile = None
    
    return render(request, 'shop/checkout.html', {
        'cart_items': cart_items,
        'total': total,
        'profile': profile,
        'stripe_public_key': settings.STRIPE_PUBLIC_KEY
    })

@login_required
@csrf_exempt
def create_payment_intent(request):
    if request.method == 'POST':
        cart_items = Cart.objects.filter(user=request.user)
        total = sum(item.subtotal for item in cart_items)
        
        try:
            intent = stripe.PaymentIntent.create(
                amount=int(total * 100),  # Convert to cents
                currency='inr',
                metadata={'user_id': request.user.id}
            )
            
            return JsonResponse({
                'clientSecret': intent.client_secret
            })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

@login_required
def order_success(request):
    if request.method == 'POST':
        # Get form data
        full_name = request.POST['full_name']
        email = request.POST['email']
        phone = request.POST['phone']
        address = request.POST['address']
        city = request.POST['city']
        state = request.POST['state']
        pincode = request.POST['pincode']
        payment_id = request.POST.get('payment_id', '')
        
        # Get cart items
        cart_items = Cart.objects.filter(user=request.user)
        total = sum(item.subtotal for item in cart_items)
        
        # Create order
        order = Order.objects.create(
            user=request.user,
            order_number=f'ORD{uuid.uuid4().hex[:8].upper()}',
            total_amount=total,
            full_name=full_name,
            email=email,
            phone=phone,
            address=address,
            city=city,
            state=state,
            pincode=pincode,
            payment_id=payment_id,
            payment_status=True
        )
        
        # Create order items and update stock
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )
            
            # Update product stock
            product = item.product
            product.stock -= item.quantity
            product.save()
        
        # Clear cart
        cart_items.delete()
        
        return render(request, 'shop/order_success.html', {'order': order})
    
    return redirect('home')

# Order Management
@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'shop/order_list.html', {'orders': orders})

@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'shop/order_detail.html', {'order': order})

@login_required
def download_invoice(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    pdf = generate_invoice_pdf(order)
    
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{order.order_number}.pdf"'
    
    return response

# User Profile
# User Profile
@login_required
def profile(request):
    from django.db.models import Sum
    
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        profile.phone = request.POST.get('phone', '')
        profile.address = request.POST.get('address', '')
        profile.city = request.POST.get('city', '')
        profile.state = request.POST.get('state', '')
        profile.pincode = request.POST.get('pincode', '')
        profile.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')
    
    # Calculate user statistics
    total_orders = request.user.order_set.count()
    delivered_orders = request.user.order_set.filter(status='delivered').count()
    shipped_orders = request.user.order_set.filter(status='shipped').count()
    pending_orders = request.user.order_set.filter(status__in=['pending', 'processing']).count()
    
    # Calculate total spent
    total_spent = request.user.order_set.filter(payment_status=True).aggregate(
        total=Sum('total_amount')
    )['total'] or 0
    
    # Get recent orders
    recent_orders = request.user.order_set.all()[:5]
    
    context = {
        'profile': profile,
        'total_orders': total_orders,
        'delivered_orders': delivered_orders,
        'shipped_orders': shipped_orders,
        'pending_orders': pending_orders,
        'total_spent': total_spent,
        'recent_orders': recent_orders,
    }
    
    return render(request, 'shop/profile.html', context)

# ============================================
# CUSTOM ADMIN DASHBOARD VIEWS
# ============================================

from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, Count, Q, Avg
from django.db.models.functions import TruncDate
from datetime import datetime, timedelta
import json

@staff_member_required
def admin_dashboard(request):
    """Custom Admin Dashboard"""
    
    # Get date range (last 30 days by default)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    # Overview Statistics
    total_orders = Order.objects.filter(created_at__gte=start_date).count()
    total_revenue = Order.objects.filter(
        payment_status=True,
        created_at__gte=start_date
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    total_customers = User.objects.filter(is_staff=False).count()
    total_products = Product.objects.count()
    
    # Pending orders
    pending_orders = Order.objects.filter(status='pending').count()
    
    # Recent orders
    recent_orders = Order.objects.all().order_by('-created_at')[:10]
    
    # Low stock products - FIXED
    low_stock_products = Product.objects.filter(
        stock__lte=10, 
        stock__gt=0,
        is_active=True
    ).order_by('stock')[:10]  # Get top 10 lowest stock
    
    # Out of stock products - FIXED
    out_of_stock = Product.objects.filter(stock=0).count()
    
    # Debug prints
    print(f"Low stock products found: {low_stock_products.count()}")
    print(f"Out of stock count: {out_of_stock}")
    
    # Sales chart data (last 7 days)
    sales_data = Order.objects.filter(
        created_at__gte=end_date - timedelta(days=7),
        payment_status=True
    ).annotate(
        date=TruncDate('created_at')
    ).values('date').annotate(
        total=Sum('total_amount'),
        count=Count('id')
    ).order_by('date')
    
    # Top selling products
    top_products = OrderItem.objects.values(
        'product__name'
    ).annotate(
        total_sold=Sum('quantity')
    ).order_by('-total_sold')[:5]
    
    context = {
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'total_customers': total_customers,
        'total_products': total_products,
        'pending_orders': pending_orders,
        'recent_orders': recent_orders,
        'low_stock_products': low_stock_products,
        'out_of_stock': out_of_stock,
        'sales_data': json.dumps(list(sales_data), default=str),
        'top_products': top_products,
    }
    
    return render(request, 'admin/dashboard.html', context)


@staff_member_required
def admin_orders(request):
    """Manage Orders"""
    
    # Filter options
    status_filter = request.GET.get('status', '')
    search_query = request.GET.get('search', '')
    
    orders = Order.objects.all().order_by('-created_at')
    
    # Apply status filter
    if status_filter:
        orders = orders.filter(status=status_filter)
        print(f"Filtering by status: {status_filter}, Found: {orders.count()}")  # Debug
    
    # Apply search filter
    if search_query:
        orders = orders.filter(
            Q(order_number__icontains=search_query) |
            Q(user__username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(full_name__icontains=search_query)
        )
        print(f"Searching for: {search_query}, Found: {orders.count()}")  # Debug
    
    context = {
        'orders': orders,
        'status_filter': status_filter,
        'search_query': search_query,
    }
    
    return render(request, 'admin/orders.html', context)

@staff_member_required
def admin_order_detail(request, pk):
    """View and Update Order Details"""
    
    order = get_object_or_404(Order, pk=pk)
    
    if request.method == 'POST':
        # Update order status
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            messages.success(request, f'Order status updated to {order.get_status_display()}')
            
            # TODO: Send email notification to customer
            
            return redirect('admin_order_detail', pk=pk)
    
    context = {
        'order': order,
        'status_choices': Order.STATUS_CHOICES,
    }
    
    return render(request, 'admin/order_detail.html', context)


@staff_member_required
def admin_products(request):
    """Manage Products"""
    
    category_filter = request.GET.get('category', '')
    search_query = request.GET.get('search', '')
    stock_filter = request.GET.get('stock', '')
    
    products = Product.objects.all().order_by('-created_at')
    
    # Apply category filter
    if category_filter:
        products = products.filter(category_id=category_filter)
        print(f"Filtering by category: {category_filter}, Found: {products.count()}")  # Debug
    
    # Apply search filter
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(brand__icontains=search_query) |
            Q(description__icontains=search_query)
        )
        print(f"Searching for: {search_query}, Found: {products.count()}")  # Debug
    
    # Apply stock filter
    if stock_filter == 'low':
        products = products.filter(stock__lte=10, stock__gt=0)
        print(f"Low stock filter: Found: {products.count()}")  # Debug
    elif stock_filter == 'out':
        products = products.filter(stock=0)
        print(f"Out of stock filter: Found: {products.count()}")  # Debug
    
    categories = Category.objects.all()
    
    context = {
        'products': products,
        'categories': categories,
        'category_filter': category_filter,
        'search_query': search_query,
        'stock_filter': stock_filter,
    }
    
    return render(request, 'admin/products.html', context)

@staff_member_required
def admin_product_edit(request, pk):
    """Edit Product"""
    
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        product.name = request.POST.get('name')
        product.brand = request.POST.get('brand')
        product.price = request.POST.get('price')
        product.stock = request.POST.get('stock')
        product.description = request.POST.get('description')
        product.specifications = request.POST.get('specifications')
        product.category_id = request.POST.get('category')
        product.is_active = request.POST.get('is_active') == 'on'
        
        if request.FILES.get('image'):
            product.image = request.FILES['image']
        
        product.save()
        messages.success(request, 'Product updated successfully!')
        return redirect('admin_products')
    
    categories = Category.objects.all()
    
    context = {
        'product': product,
        'categories': categories,
    }
    
    return render(request, 'admin/product_edit.html', context)


@staff_member_required
def admin_product_add(request):
    """Add New Product"""
    
    if request.method == 'POST':
        product = Product.objects.create(
            name=request.POST.get('name'),
            brand=request.POST.get('brand'),
            price=request.POST.get('price'),
            stock=request.POST.get('stock', 0),
            description=request.POST.get('description'),
            specifications=request.POST.get('specifications'),
            category_id=request.POST.get('category'),
            is_active=request.POST.get('is_active') == 'on'
        )
        
        if request.FILES.get('image'):
            product.image = request.FILES['image']
            product.save()
        
        messages.success(request, 'Product added successfully!')
        return redirect('admin_products')
    
    categories = Category.objects.all()
    
    context = {
        'categories': categories,
    }
    
    return render(request, 'admin/product_add.html', context)


@staff_member_required
def admin_customers(request):
    """Manage Customers"""
    
    customers = User.objects.filter(is_staff=False).annotate(
        total_orders=Count('order'),
        total_spent=Sum('order__total_amount')
    ).order_by('-date_joined')
    
    search_query = request.GET.get('search', '')
    if search_query:
        customers = customers.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    context = {
        'customers': customers,
        'search_query': search_query,
    }
    
    return render(request, 'admin/customers.html', context)


@staff_member_required
def admin_analytics(request):
    """Analytics Dashboard"""
    
    # Date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    # Revenue by day
    daily_revenue = Order.objects.filter(
        payment_status=True,
        created_at__gte=start_date
    ).annotate(
        date=TruncDate('created_at')
    ).values('date').annotate(
        revenue=Sum('total_amount'),
        orders=Count('id')
    ).order_by('date')
    
    # Category wise sales
    category_sales = OrderItem.objects.filter(
        order__payment_status=True,
        order__created_at__gte=start_date
    ).values(
        'product__category__name'
    ).annotate(
        total=Sum('quantity')
    ).order_by('-total')
    
    # Top customers
    top_customers = User.objects.filter(
        is_staff=False
    ).annotate(
        total_spent=Sum('order__total_amount'),
        order_count=Count('order')
    ).filter(total_spent__isnull=False).order_by('-total_spent')[:10]
    
    context = {
        'daily_revenue': json.dumps(list(daily_revenue), default=str),
        'category_sales': category_sales,
        'top_customers': top_customers,
    }
    
    return render(request, 'admin/analytics.html', context)


@staff_member_required
def admin_settings(request):
    """Admin Settings"""
    
    if request.method == 'POST':
        # Handle settings update
        messages.success(request, 'Settings updated successfully!')
        return redirect('admin_settings')
    
    context = {}
    
    return render(request, 'admin/settings.html', context)