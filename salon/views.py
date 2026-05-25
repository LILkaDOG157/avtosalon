from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Count, Sum
from django.core.paginator import Paginator
from django.utils import timezone
from django.http import Http404
from .models import Car, Client, Sale, Manufacturer, SecretLink, Video, SiteSettings


def index(request):
    """Главная страница - информация о салоне и 5 лучших автомобилей"""
    # Получаем 5 лучших автомобилей (можно по цене, по году, или просто последние добавленные)
    best_cars = Car.objects.filter(status='available').select_related('manufacturer').order_by('-created_at', 'price')[:5]
    
    # Статистика для главной страницы
    total_cars = Car.objects.filter(status='available').count()
    manufacturers_count = Manufacturer.objects.annotate(
        car_count=Count('car', filter=Q(car__status='available'))
    ).filter(car_count__gt=0).count()
    
    # Получаем активное видео для главной страницы
    videos = Video.objects.filter(is_active=True).order_by('order', '-created_at')
    
    # Получаем настройки сайта
    site_settings = SiteSettings.load()
    
    context = {
        'best_cars': best_cars,
        'total_cars': total_cars,
        'manufacturers_count': manufacturers_count,
        'videos': videos,
        'site_settings': site_settings,
    }
    
    return render(request, 'salon/index.html', context)


def catalog(request):
    """Каталог автомобилей - список всех автомобилей с фильтрацией"""
    cars_list = Car.objects.filter(status='available').select_related('manufacturer')
    
    # Поиск
    search_query = request.GET.get('search', '')
    if search_query:
        cars_list = cars_list.filter(
            Q(manufacturer__name__icontains=search_query) |
            Q(model__icontains=search_query) |
            Q(color__icontains=search_query)
        )
    
    # Фильтрация по производителю
    manufacturer_filter = request.GET.get('manufacturer', '')
    if manufacturer_filter:
        cars_list = cars_list.filter(manufacturer_id=manufacturer_filter)
    
    # Фильтрация по цене
    price_min = request.GET.get('price_min', '')
    price_max = request.GET.get('price_max', '')
    if price_min:
        cars_list = cars_list.filter(price__gte=price_min)
    if price_max:
        cars_list = cars_list.filter(price__lte=price_max)
    
    # Сортировка
    sort_by = request.GET.get('sort', '-created_at')
    cars_list = cars_list.order_by(sort_by)
    
    # Пагинация
    paginator = Paginator(cars_list, 9)
    page_number = request.GET.get('page')
    cars = paginator.get_page(page_number)
    
    # Для фильтра производителей
    manufacturers = Manufacturer.objects.annotate(
        car_count=Count('car', filter=Q(car__status='available'))
    ).filter(car_count__gt=0)
    
    context = {
        'cars': cars,
        'manufacturers': manufacturers,
        'search_query': search_query,
        'manufacturer_filter': manufacturer_filter,
        'price_min': price_min,
        'price_max': price_max,
        'sort_by': sort_by,
    }
    
    return render(request, 'salon/catalog.html', context)


def car_detail(request, car_id):
    """Детальная информация об автомобиле"""
    car = get_object_or_404(Car.objects.select_related('manufacturer'), id=car_id)
    
    context = {
        'car': car,
    }
    
    return render(request, 'salon/car_detail.html', context)


def clients(request):
    """Список клиентов"""
    clients_list = Client.objects.all()
    
    search_query = request.GET.get('search', '')
    if search_query:
        clients_list = clients_list.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query)
        )
    
    paginator = Paginator(clients_list, 20)
    page_number = request.GET.get('page')
    clients_page = paginator.get_page(page_number)
    
    context = {
        'clients': clients_page,
        'search_query': search_query,
    }
    
    return render(request, 'salon/clients.html', context)


def sales(request):
    """Список продаж"""
    sales_list = Sale.objects.select_related('car', 'car__manufacturer', 'client').all()
    
    search_query = request.GET.get('search', '')
    if search_query:
        sales_list = sales_list.filter(
            Q(car__manufacturer__name__icontains=search_query) |
            Q(car__model__icontains=search_query) |
            Q(client__first_name__icontains=search_query) |
            Q(client__last_name__icontains=search_query)
        )
    
    # Статистика
    total_revenue = sales_list.aggregate(Sum('sale_price'))['sale_price__sum'] or 0
    total_sales = sales_list.count()
    
    paginator = Paginator(sales_list, 20)
    page_number = request.GET.get('page')
    sales_page = paginator.get_page(page_number)
    
    context = {
        'sales': sales_page,
        'search_query': search_query,
        'total_revenue': total_revenue,
        'total_sales': total_sales,
    }
    
    return render(request, 'salon/sales.html', context)


def statistics(request):
    """Страница статистики"""
    total_cars = Car.objects.count()
    available_cars = Car.objects.filter(status='available').count()
    sold_cars = Car.objects.filter(status='sold').count()
    
    total_sales = Sale.objects.count()
    total_revenue = Sale.objects.aggregate(Sum('sale_price'))['sale_price__sum'] or 0
    avg_sale_price = total_revenue / total_sales if total_sales > 0 else 0
    
    # Популярные производители
    popular_manufacturers = Manufacturer.objects.annotate(
        sale_count=Count('car__sale')
    ).filter(sale_count__gt=0).order_by('-sale_count')[:5]
    
    # Последние продажи
    recent_sales = Sale.objects.select_related('car', 'car__manufacturer', 'client')[:10]
    
    context = {
        'total_cars': total_cars,
        'available_cars': available_cars,
        'sold_cars': sold_cars,
        'total_sales': total_sales,
        'total_revenue': total_revenue,
        'avg_sale_price': avg_sale_price,
        'popular_manufacturers': popular_manufacturers,
        'recent_sales': recent_sales,
    }
    
    return render(request, 'salon/statistics.html', context)


def secret_link_router(request, token):
    """Маршрутизатор для секретных ссылок"""
    try:
        secret_link = SecretLink.objects.get(token=token, is_active=True)
        
        # Проверка срока действия
        if secret_link.expires_at and secret_link.expires_at < timezone.now():
            return render(request, 'salon/secret_expired.html', {
                'message': 'Ссылка истекла'
            }, status=403)
        
        # Перенаправляем в зависимости от типа ссылки
        if secret_link.link_type == 'clients':
            return secret_clients(request, token)
        elif secret_link.link_type == 'sales':
            return secret_sales(request, token)
        else:
            raise Http404("Неизвестный тип ссылки")
            
    except SecretLink.DoesNotExist:
        raise Http404("Страница не найдена")


def secret_clients(request, token):
    """Секретная страница клиентов"""
    secret_link = SecretLink.objects.get(token=token)
    
    # Увеличиваем счетчик использований
    secret_link.access_count += 1
    secret_link.save(update_fields=['access_count'])
    
    # Получаем список клиентов
    clients_list = Client.objects.all()
    
    search_query = request.GET.get('search', '')
    if search_query:
        clients_list = clients_list.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query)
        )
    
    paginator = Paginator(clients_list, 20)
    page_number = request.GET.get('page')
    clients_page = paginator.get_page(page_number)
    
    context = {
        'clients': clients_page,
        'search_query': search_query,
        'secret_link': secret_link,
    }
    
    return render(request, 'salon/secret_clients.html', context)


def secret_sales(request, token):
    """Секретная страница продаж"""
    secret_link = SecretLink.objects.get(token=token)
    
    # Увеличиваем счетчик использований
    secret_link.access_count += 1
    secret_link.save(update_fields=['access_count'])
    
    # Получаем список продаж
    sales_list = Sale.objects.select_related('car', 'car__manufacturer', 'client').all()
    
    search_query = request.GET.get('search', '')
    if search_query:
        sales_list = sales_list.filter(
            Q(car__manufacturer__name__icontains=search_query) |
            Q(car__model__icontains=search_query) |
            Q(client__first_name__icontains=search_query) |
            Q(client__last_name__icontains=search_query)
        )
    
    # Статистика
    total_revenue = sales_list.aggregate(Sum('sale_price'))['sale_price__sum'] or 0
    total_sales = sales_list.count()
    
    paginator = Paginator(sales_list, 20)
    page_number = request.GET.get('page')
    sales_page = paginator.get_page(page_number)
    
    context = {
        'sales': sales_page,
        'search_query': search_query,
        'total_revenue': total_revenue,
        'total_sales': total_sales,
        'secret_link': secret_link,
    }
    
    return render(request, 'salon/secret_sales.html', context)
