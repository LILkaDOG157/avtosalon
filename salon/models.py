from django.db import models
from django.core.validators import MinValueValidator
from django.utils.crypto import get_random_string
import uuid


class Manufacturer(models.Model):
    """Производитель автомобиля"""
    name = models.CharField(max_length=100, verbose_name='Название')
    country = models.CharField(max_length=100, verbose_name='Страна')
    
    class Meta:
        verbose_name = 'Производитель'
        verbose_name_plural = 'Производители'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Car(models.Model):
    """Автомобиль"""
    FUEL_CHOICES = [
        ('petrol', 'Бензин'),
        ('diesel', 'Дизель'),
        ('electric', 'Электрический'),
        ('hybrid', 'Гибрид'),
    ]
    
    TRANSMISSION_CHOICES = [
        ('manual', 'Механическая'),
        ('automatic', 'Автоматическая'),
        ('cvt', 'Вариатор'),
    ]
    
    STATUS_CHOICES = [
        ('available', 'В наличии'),
        ('sold', 'Продано'),
        ('reserved', 'Зарезервировано'),
    ]
    
    manufacturer = models.ForeignKey(Manufacturer, on_delete=models.CASCADE, verbose_name='Производитель')
    model = models.CharField(max_length=100, verbose_name='Модель')
    year = models.IntegerField(verbose_name='Год выпуска', validators=[MinValueValidator(1900)])
    color = models.CharField(max_length=50, verbose_name='Цвет')
    mileage = models.IntegerField(verbose_name='Пробег (км)', validators=[MinValueValidator(0)])
    fuel_type = models.CharField(max_length=20, choices=FUEL_CHOICES, verbose_name='Тип топлива')
    transmission = models.CharField(max_length=20, choices=TRANSMISSION_CHOICES, verbose_name='Коробка передач')
    engine_volume = models.DecimalField(max_digits=4, decimal_places=2, verbose_name='Объем двигателя (л)')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена', validators=[MinValueValidator(0)])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available', verbose_name='Статус')
    description = models.TextField(blank=True, verbose_name='Описание')
    image = models.ImageField(upload_to='cars/', blank=True, null=True, verbose_name='Фото')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Автомобиль'
        verbose_name_plural = 'Автомобили'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.manufacturer} {self.model} ({self.year})"


class Client(models.Model):
    """Клиент"""
    first_name = models.CharField(max_length=100, verbose_name='Имя')
    last_name = models.CharField(max_length=100, verbose_name='Фамилия')
    email = models.EmailField(verbose_name='Email')
    phone = models.CharField(max_length=20, verbose_name='Телефон')
    address = models.TextField(blank=True, verbose_name='Адрес')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата регистрации')
    
    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'
        ordering = ['last_name', 'first_name']
    
    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class Sale(models.Model):
    """Продажа"""
    car = models.ForeignKey(Car, on_delete=models.CASCADE, verbose_name='Автомобиль')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, verbose_name='Клиент')
    sale_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена продажи', validators=[MinValueValidator(0)])
    sale_date = models.DateField(verbose_name='Дата продажи')
    notes = models.TextField(blank=True, verbose_name='Примечания')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания записи')
    
    class Meta:
        verbose_name = 'Продажа'
        verbose_name_plural = 'Продажи'
        ordering = ['-sale_date']
    
    def __str__(self):
        return f"Продажа {self.car} клиенту {self.client} от {self.sale_date}"
    
    def save(self, *args, **kwargs):
        """При сохранении продажи меняем статус автомобиля на 'sold'"""
        super().save(*args, **kwargs)
        self.car.status = 'sold'
        self.car.save()


class SecretLink(models.Model):
    """Секретная ссылка для доступа к страницам"""
    LINK_TYPES = [
        ('clients', 'Страница клиентов'),
        ('sales', 'Страница продаж'),
    ]
    
    token = models.CharField(max_length=64, unique=True, verbose_name='Токен')
    link_type = models.CharField(max_length=20, choices=LINK_TYPES, verbose_name='Тип страницы')
    description = models.CharField(max_length=200, blank=True, verbose_name='Описание')
    is_active = models.BooleanField(default=True, verbose_name='Активна')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    expires_at = models.DateTimeField(null=True, blank=True, verbose_name='Действует до')
    access_count = models.IntegerField(default=0, verbose_name='Количество использований')
    
    class Meta:
        verbose_name = 'Секретная ссылка'
        verbose_name_plural = 'Секретные ссылки'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_link_type_display()} - {self.token[:16]}... ({'активна' if self.is_active else 'неактивна'})"
    
    def save(self, *args, **kwargs):
        if not self.token:
            # Генерируем уникальный токен
            self.token = get_random_string(32) + str(uuid.uuid4()).replace('-', '')[:32]
        super().save(*args, **kwargs)
    
    def get_full_url(self, request):
        """Получить полный URL ссылки"""
        return request.build_absolute_uri(f'/secret/{self.token}/')


class Video(models.Model):
    """Видео для главной страницы"""
    title = models.CharField(max_length=200, verbose_name='Название', blank=True)
    video_file = models.FileField(upload_to='videos/', verbose_name='Видео файл')
    is_active = models.BooleanField(default=True, verbose_name='Активно')
    order = models.IntegerField(default=0, verbose_name='Порядок отображения', help_text='Чем меньше число, тем выше в списке')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    
    class Meta:
        verbose_name = 'Видео'
        verbose_name_plural = 'Видео'
        ordering = ['order', '-created_at']
    
    def __str__(self):
        return self.title or f"Видео {self.id}"


class SiteSettings(models.Model):
    """Настройки и контент сайта"""
    # Главная страница
    main_title = models.CharField(max_length=200, default='Добро пожаловать в наш автосалон!', verbose_name='Главный заголовок')
    main_subtitle = models.CharField(max_length=300, default='Лучший выбор автомобилей для вас', verbose_name='Подзаголовок')
    
    # О салоне
    about_title = models.CharField(max_length=200, default='О нашем автосалоне', verbose_name='Заголовок "О салоне"')
    about_text_1 = models.TextField(default='У нас в наличии множество автомобилей от ведущих производителей. Мы предлагаем широкий выбор моделей различных классов - от компактных городских автомобилей до премиальных внедорожников.', verbose_name='Текст блока 1')
    about_text_2 = models.TextField(default='Представляем автомобили от ведущих мировых брендов, включая Toyota, BMW, Mercedes-Benz, Audi, Tesla и многие другие. Каждый автомобиль проходит тщательную проверку перед продажей.', verbose_name='Текст блока 2')
    about_text_3 = models.TextField(default='✓ Гарантия качества\n✓ Честные цены\n✓ Профессиональное обслуживание\n✓ Помощь в оформлении документов\n✓ Трейд-ин вашего автомобиля', verbose_name='Текст блока 3')
    
    # Контакты
    contact_address = models.CharField(max_length=200, default='г. Москва, ул. Автомобильная, д. 1', verbose_name='Адрес')
    contact_phone = models.CharField(max_length=50, default='+7 (495) 123-45-67', verbose_name='Телефон')
    contact_email = models.EmailField(default='info@autosalon.ru', verbose_name='Email')
    contact_hours = models.CharField(max_length=100, default='Пн-Вс: 9:00 - 21:00', verbose_name='Режим работы')
    
    # Футер
    footer_text = models.CharField(max_length=200, default='© 2024 Автосалон. Все права защищены.', verbose_name='Текст в футере')
    
    # Мета-информация
    site_name = models.CharField(max_length=100, default='Автосалон', verbose_name='Название сайта')
    site_description = models.TextField(default='Современный автосалон с широким выбором автомобилей', verbose_name='Описание сайта')
    
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Настройки сайта'
        verbose_name_plural = 'Настройки сайта'
    
    def __str__(self):
        return 'Настройки сайта'
    
    def save(self, *args, **kwargs):
        # Разрешаем только одну запись
        self.pk = 1
        super().save(*args, **kwargs)
    
    @classmethod
    def load(cls):
        """Загрузить настройки сайта (создать по умолчанию, если не существует)"""
        obj, created = cls.objects.get_or_create(pk=1)
        return obj
