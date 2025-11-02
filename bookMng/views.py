from django.shortcuts import render,redirect,get_object_or_404
from django.http import HttpResponse
# Create your views here.
from .models import MainMenu
from .forms import BookForm
from django.http import HttpResponseRedirect

from .models import Book

from django.views.generic.edit import CreateView
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy


def index(request):
    return render(request,
                  'bookMng/index.html',
                  {
                      'item_list': MainMenu.objects.all()
                  })


def postbook(request):
    submitted = False
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            #form.save()
            book = form.save(commit=False)
            try:
                book.username = request.user
            except Exception:
                pass
            book.save()
            return HttpResponseRedirect('/postbook?submitted=True')
    else:
        form = BookForm()
        if 'submitted' in request.GET:
            submitted = True
    return render(request,
                  'bookMng/postbook.html',
                  {
                      'form': form,
                      'item_list': MainMenu.objects.all(),
                      'submitted': submitted
                  })


def displaybooks(request):
    books = Book.objects.all()
    for b in books:
        b.pic_path = b.picture.url[14:]
    return render(request,
                  'bookMng/displaybooks.html',
                  {
                      'item_list': MainMenu.objects.all(),
                      'books': books
                  })


class Register(CreateView):
    template_name = 'registration/register.html'
    form_class = UserCreationForm
    success_url = reverse_lazy('register-success')

    def form_valid(self, form):
        form.save()
        return HttpResponseRedirect(self.success_url)


def book_detail(request, book_id):
    book = Book.objects.get(id=book_id)

    book.pic_path = book.picture.url[14:]
    return render(request,
                  'bookMng/book_detail.html',
                  {
                      'item_list': MainMenu.objects.all(),
                      'book': book
                  })

def mybooks(request):
    books = Book.objects.filter(username=request.user)
    for b in books:
        b.pic_path = b.picture.url[14:]
    return render(request,
                  'bookMng/mybooks.html',
                  {
                      'item_list': MainMenu.objects.all(),
                      'books': books
                  })


def book_delete(request, book_id):
    book = Book.objects.get(id=book_id)
    book.delete()

    return render(request,
                  'bookMng/book_delete.html',
                  {
                      'item_list': MainMenu.objects.all(),
                  })
"""NEW"""

def _get_cart(session):
    return session.get('cart', {})

def _save_cart(session, cart):
    session['cart'] = cart
    session.modified = True


def add_to_cart(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    cart = _get_cart(request.session)
    key = str(book.id)

    if key in cart:
        cart[key]['qty'] += 1
    else:
        cart[key] = {
            'title': book.name,
            'price': float(book.price),
            'qty': 1,
        }

    _save_cart(request.session, cart)
    return redirect('displaybooks')


def view_cart(request):
    cart = _get_cart(request.session)

    items = []
    total = 0.0

    for book_id, entry in cart.items():
        line_total = entry['price'] * entry['qty']
        total += line_total

        items.append({
            'book_id': book_id,
            'title': entry['title'],
            'price': entry['price'],
            'qty': entry['qty'],
            'line_total': line_total,
        })

    context = {
        'items': items,
        'total': total,
    }
    return render(request, 'bookMng/cart.html', context)


def remove_from_cart(request, book_id):
    cart = _get_cart(request.session)
    key = str(book_id)

    if key in cart:
        del cart[key]

    _save_cart(request.session, cart)
    return redirect('view_cart')