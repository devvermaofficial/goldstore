from django.shortcuts import render, get_object_or_404
from .models import Product, Category
from django.shortcuts import redirect
from .forms import CheckoutForm
from .models import Order, OrderItem

def product_list(request, category_id=None):
    category = None
    products = Product.objects.all()
    if category_id:
        category = get_object_or_404(Category, id=category_id)
        products = products.filter(category=category)
    return render(request, 'store/product_list.html', {'category': category, 'products': products})

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'store/product_detail.html', {'product': product})

def cart_add(request, product_id):
    cart = request.session.get('cart', {})
    quantity = int(request.POST.get('quantity', 1))
    cart[product_id] = cart.get(product_id, 0) + quantity
    request.session['cart'] = cart
    return redirect('store:cart_detail')

def cart_detail(request):
    cart = request.session.get('cart', {})
    products = Product.objects.filter(id__in=cart.keys())
    cart_items = []
    total = 0
    for product in products:
        qty = cart[str(product.id)]
        subtotal = product.price * qty
        total += subtotal
        cart_items.append({'product': product, 'quantity': qty, 'subtotal': subtotal})
    return render(request, 'store/cart_detail.html', {'cart_items': cart_items, 'total': total})

def cart_remove(request, product_id):
    cart = request.session.get('cart', {})
    if str(product_id) in cart:
        del cart[str(product_id)]
        request.session['cart'] = cart
    return redirect('store:cart_detail')

def checkout(request):
    cart = request.session.get('cart', {})
    products = Product.objects.filter(id__in=cart.keys())

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid() and products:
            order = Order.objects.create(
                customer_name=form.cleaned_data['customer_name'],
                customer_address=form.cleaned_data['customer_address'],
                customer_phone=form.cleaned_data['customer_phone'],
            )
            for product in products:
                quantity = cart[str(product.id)]
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    price=product.price
                )
            request.session['cart'] = {}  # Clear cart
            return render(request, 'store/order_success.html', {'order': order})
    else:
        form = CheckoutForm()

    cart_items = []
    total = 0
    for product in products:
        qty = cart[str(product.id)]
        subtotal = product.price * qty
        total += subtotal
        cart_items.append({'product': product, 'quantity': qty, 'subtotal': subtotal})

    return render(request, 'store/checkout.html', {'form': form, 'cart_items': cart_items, 'total': total})