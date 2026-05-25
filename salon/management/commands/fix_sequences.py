"""
Django management команда для исправления последовательностей PostgreSQL
Использование: python manage.py fix_sequences
"""
from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = 'Исправляет последовательности (sequences) в PostgreSQL после вставки данных с явными ID'

    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            # Список таблиц и их последовательностей
            sequences = [
                ('salon_manufacturer', 'salon_manufacturer_id_seq'),
                ('salon_car', 'salon_car_id_seq'),
                ('salon_client', 'salon_client_id_seq'),
                ('salon_sale', 'salon_sale_id_seq'),
                ('salon_secretlink', 'salon_secretlink_id_seq'),
                ('salon_video', 'salon_video_id_seq'),
                ('salon_sitesettings', 'salon_sitesettings_id_seq'),
            ]
            
            self.stdout.write('Исправление последовательностей...')
            
            for table_name, sequence_name in sequences:
                try:
                    # Получаем максимальный ID из таблицы
                    cursor.execute(f"SELECT MAX(id) FROM {table_name}")
                    max_id = cursor.fetchone()[0] or 0
                    
                    # Устанавливаем последовательность на максимальный ID + 1
                    new_value = max_id + 1 if max_id > 0 else 1
                    cursor.execute(f"SELECT setval('{sequence_name}', {new_value}, true)")
                    
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'✓ {table_name}: последовательность установлена на {new_value}'
                        )
                    )
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(
                            f'✗ Ошибка при исправлении {table_name}: {str(e)}'
                        )
                    )
            
            self.stdout.write(self.style.SUCCESS('\nПоследовательности успешно исправлены!'))
