from .models import SiteSettings


def site_settings(request):
    """Контекстный процессор для добавления настроек сайта во все шаблоны"""
    return {
        'site_settings': SiteSettings.load()
    }
