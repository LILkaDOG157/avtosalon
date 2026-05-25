from django.contrib import admin
from django.utils.html import format_html, mark_safe
from django.urls import reverse
from django.shortcuts import redirect
from .models import Manufacturer, Car, Client, Sale, SecretLink, Video, SiteSettings


@admin.register(Manufacturer)
class ManufacturerAdmin(admin.ModelAdmin):
    list_display = ['name', 'country']
    search_fields = ['name', 'country']


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ['manufacturer', 'model', 'year', 'price', 'status', 'created_at']
    list_filter = ['status', 'manufacturer', 'fuel_type', 'transmission', 'year']
    search_fields = ['manufacturer__name', 'model', 'color']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Основная информация', {
            'fields': ('manufacturer', 'model', 'year', 'color', 'status')
        }),
        ('Характеристики', {
            'fields': ('mileage', 'fuel_type', 'transmission', 'engine_volume')
        }),
        ('Финансы', {
            'fields': ('price',)
        }),
        ('Дополнительно', {
            'fields': ('description', 'image', 'created_at', 'updated_at')
        }),
    )


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['last_name', 'first_name', 'email', 'phone', 'created_at']
    search_fields = ['first_name', 'last_name', 'email', 'phone']
    readonly_fields = ['created_at']


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['car', 'client', 'sale_price', 'sale_date', 'created_at']
    list_filter = ['sale_date']
    search_fields = ['car__manufacturer__name', 'car__model', 'client__last_name', 'client__first_name']
    readonly_fields = ['created_at']
    date_hierarchy = 'sale_date'


@admin.register(SecretLink)
class SecretLinkAdmin(admin.ModelAdmin):
    list_display = ['link_type', 'token_short', 'description', 'is_active', 'access_count', 'created_at', 'get_link']
    list_filter = ['link_type', 'is_active', 'created_at']
    search_fields = ['token', 'description']
    readonly_fields = ['token', 'created_at', 'access_count', 'link_preview']
    fieldsets = (
        ('Основная информация', {
            'fields': ('link_type', 'description', 'is_active')
        }),
        ('Безопасность', {
            'fields': ('token', 'expires_at', 'access_count')
        }),
        ('Ссылка', {
            'fields': ('link_preview',)
        }),
        ('Системная информация', {
            'fields': ('created_at',)
        }),
    )
    
    def get_form(self, request, obj=None, **kwargs):
        # Сохраняем request для использования в link_preview
        self._request = request
        form = super().get_form(request, obj, **kwargs)
        # Автоматически подставляем link_type из GET параметра
        link_type = request.GET.get('link_type', '')
        if link_type and not obj:
            form.base_fields['link_type'].initial = link_type
        return form
    
    def save_model(self, request, obj, form, change):
        # Если токен не установлен, он сгенерируется автоматически в методе save модели
        super().save_model(request, obj, form, change)
    
    def token_short(self, obj):
        return f"{obj.token[:16]}..." if obj.token else "-"
    token_short.short_description = 'Токен'
    
    def get_link(self, obj):
        if obj.token:
            return format_html(
                '<a href="/secret/{}/" target="_blank" style="padding: 5px 10px; background: #417690; color: white; text-decoration: none; border-radius: 4px;">Открыть</a>',
                obj.token
            )
        return "-"
    get_link.short_description = 'Ссылка'
    
    def link_preview(self, obj):
        if obj and obj.id and obj.token:  # Если объект уже сохранен
            # Получаем базовый URL из сохраненного request
            request = getattr(self, '_request', None)
            if request:
                base_url = request.build_absolute_uri('/')[:-1]
            else:
                base_url = "http://127.0.0.1:8000"
            
            full_url = f"{base_url}/secret/{obj.token}/"
            return format_html(
                '<div style="padding: 10px; background: #f0f0f0; border-radius: 4px; word-break: break-all;">'
                '<strong>URL:</strong><br>'
                '<a href="{}" target="_blank" style="color: #417690;">{}</a><br><br>'
                '<small style="color: #666;">Скопируйте эту ссылку и отправьте тем, кому нужен доступ</small>'
                '</div>',
                full_url, full_url
            )
        # Если объект еще не создан
        return mark_safe(
            '<div style="padding: 10px; background: #fff3cd; border-radius: 4px; color: #856404;">'
            'Токен будет создан автоматически после сохранения'
            '</div>'
        )
    link_preview.short_description = 'Предпросмотр ссылки'


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ['title', 'is_active', 'order', 'created_at', 'video_preview']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title']
    list_editable = ['is_active', 'order']
    readonly_fields = ['created_at', 'video_preview']
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'video_file', 'is_active', 'order')
        }),
        ('Предпросмотр', {
            'fields': ('video_preview',)
        }),
        ('Системная информация', {
            'fields': ('created_at',)
        }),
    )
    
    def video_preview(self, obj):
        if obj.id and obj.video_file:
            return format_html(
                '<video controls style="max-width: 100%; max-height: 300px; border-radius: 8px;">'
                '<source src="{}" type="video/mp4">'
                'Ваш браузер не поддерживает видео.'
                '</video>',
                obj.video_file.url
            )
        return mark_safe(
            '<div style="padding: 10px; background: #fff3cd; border-radius: 4px; color: #856404;">'
            'Видео будет отображаться после загрузки файла'
            '</div>'
        )
    video_preview.short_description = 'Предпросмотр видео'


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    """Админка для редактирования контента сайта"""
    
    def has_add_permission(self, request):
        # Разрешаем только одну запись
        return not SiteSettings.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        # Запрещаем удаление
        return False
    
    fieldsets = (
        ('Главная страница', {
            'fields': ('main_title', 'main_subtitle'),
            'description': 'Настройки главной страницы'
        }),
        ('О салоне', {
            'fields': ('about_title', 'about_text_1', 'about_text_2', 'about_text_3'),
            'description': 'Текстовые блоки на главной странице'
        }),
        ('Контакты', {
            'fields': ('contact_address', 'contact_phone', 'contact_email', 'contact_hours'),
            'description': 'Контактная информация'
        }),
        ('Футер', {
            'fields': ('footer_text',),
        }),
        ('Мета-информация', {
            'fields': ('site_name', 'site_description'),
            'description': 'Общая информация о сайте'
        }),
        ('Системная информация', {
            'fields': ('updated_at',),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['updated_at']
    
    def get_object(self, request, object_id=None, from_field=None):
        # Всегда возвращаем единственный объект
        obj, created = SiteSettings.objects.get_or_create(pk=1)
        return obj


