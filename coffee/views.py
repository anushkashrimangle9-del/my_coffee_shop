from django.shortcuts import render ,redirect,get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login as auth_login
from django.contrib.auth.views import LoginView
from django.contrib.auth.decorators import login_required
from .models import coffee ,CartItem

# Create your views here.


@login_required
def home(request):
    coffees = coffee.objects.all()
    cart_count = CartItem.objects.count()
    return render(request, 'home.html', {'coffee': coffees, 'cart_count': cart_count})


# READ - show cart
def cart_view(request):
    cart_items = CartItem.objects.all()
    total = sum(item.total_price for item in cart_items)
    cart_count = CartItem.objects.count()
    return render(request, 'cart.html', {'cart_items': cart_items, 'total': total, 'cart_count': cart_count})

# CREATE - add product to cart
def add_to_cart(request, product_id):
    product = get_object_or_404(coffee, id=product_id)
    cart_item, created = CartItem.objects.get_or_create(product=product)
    if not created:
        cart_item.quantity += 1
    cart_item.save()
    return redirect('cart')

# UPDATE - change quantity
@csrf_exempt
def update_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    if request.method == 'POST':
        new_quantity = int(request.POST.get('quantity'))
        item.quantity = new_quantity
        item.save()
    return redirect('cart')

# DELETE - remove from cart
@csrf_exempt
def delete_cart_item(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    item.delete()
    return redirect('cart')

# Simple JSON API to list coffees (for Postman testing)
def coffees_json(request):
    items = coffee.objects.all()
    data = []
    for c in items:
        img = None
        if getattr(c, 'image_url', None):
            img = c.image_url
        elif c.image:
            try:
                img = c.image.url
            except Exception:
                img = None
        data.append({
            'id': c.id,
            'name': c.name,
            'price': c.price,
            'quantity': c.quantity,
            'image': img,
        })
    return JsonResponse(data, safe=False)

# Login view with cart count
class CoffeeLoginView(LoginView):
    template_name = 'login.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cart_count'] = CartItem.objects.count()
        return context

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Username',
        })
        form.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Password',
        })
        return form

# Registration
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    cart_count = CartItem.objects.count()
    return render(request, 'register.html', {'form': form, 'cart_count': cart_count})