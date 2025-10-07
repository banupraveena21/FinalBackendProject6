from django.shortcuts import render, get_object_or_404, redirect
from .models import Category, Product, Order, OrderItem
from .forms import CheckoutForm
from decimal import Decimal
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

def home(request):
    categories = Category.objects.all()
    products = Product.objects.all()
    return render(request, 'shop/home.html', {'categories': categories, 'products': products})

def category_view(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = category.products.all()
    return render(request, 'shop/category.html', {'category': category, 'products': products})

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    return render(request, 'shop/product_detail.html', {'product': product})

def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = Decimal('0.00')
    for prod_id, qty in cart.items():
        product = get_object_or_404(Product, pk=prod_id)
        item_total = product.price * qty
        total += item_total
        cart_items.append({
            'product': product,
            'quantity': qty,
            'item_total': item_total
        })
    return render(request, 'shop/cart.html', {'cart_items': cart_items, 'total': total})

def cart_add(request, product_id):
    cart = request.session.get('cart', {})
    cart[str(product_id)] = cart.get(str(product_id), 0) + 1
    request.session['cart'] = cart
    return redirect('shop:cart')

def cart_remove(request, product_id):
    cart = request.session.get('cart', {})
    if str(product_id) in cart:
        del cart[str(product_id)]
    request.session['cart'] = cart
    return redirect('shop:cart')

def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('shop:home')
    
    form = CheckoutForm(request.POST or None)

    if request.method == 'POST':
        order = form.save(commit=False)
        order.paid = True
        order.save()

        for prod_id, qty in cart.items():
            product = get_object_or_404(Product, pk=prod_id)
            OrderItem.objects.create(order=order, product=product, price=product.price, quantity=qty)
            product.stock -= qty
            product.save()

        request.session['cart'] = {}
        request.session['last_order_id'] = order.id
        return redirect('shop:payment_done')

    return render(request, 'shop/checkout.html', {'form': form})

def payment_done(request):
    return render(request, 'shop/payment_success.html')

def invoice_view(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    return render(request, 'shop/invoice.html', {'order': order})
