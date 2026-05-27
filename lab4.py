
# ИЗМЕНЕНИЕ В КЛОНЕ - конфликт
# ИЗМЕНЕНИЕ В ОРИГИНАЛЕ - конфликт

# Лабораторная работа №4 - Управление чеками
# Версия 2.0
import os
import csv
from datetime import datetime
from collections.abc import Iterator


# ==================== БАЗОВЫЙ КЛАСС ====================
class BaseEntity:
    """Базовый класс для всех сущностей"""
    
    def __init__(self, **kwargs):
        # Временно отключаем контроль __setattr__ при инициализации
        self._locked = False
        for key, value in kwargs.items():
            super().__setattr__(key, value)
    
    def __setattr__(self, name, value):
        """Перегрузка __setattr__ для контроля установки значений"""
        # Защита от бесконечной рекурсии
        if name == '_locked':
            super().__setattr__(name, value)
        elif not getattr(self, '_locked', False):
            super().__setattr__(name, value)
        else:
            raise AttributeError(f"Невозможно изменить атрибут '{name}' - объект заблокирован")
    
    def lock(self):
        """Блокирует объект от изменений"""
        self._locked = True
    
    def __repr__(self):
        """Перегрузка repr для красивого отображения"""
        attrs = []
        for k, v in self.__dict__.items():
            if not k.startswith('_'):
                attrs.append(f"{k}={v!r}")
        return f"{self.__class__.__name__}({', '.join(attrs)})"


# ==================== КЛАСС ЧЕКА ====================
class Check(BaseEntity):
    """Класс, представляющий чек"""
    
    _counter = 0  # Статическое поле для подсчета чеков
    
    def __init__(self, number, datetime_str, summa, product):
        super().__init__(
            number=number,
            datetime=datetime_str,
            summa=summa,
            product=product
        )
        Check._counter += 1
        self.lock()  # Блокируем после создания
    
    @staticmethod
    def get_total_checks_count():
        """Статический метод: возвращает общее количество созданных чеков"""
        return Check._counter
    
    @staticmethod
    def validate_summa(summa):
        """Статический метод: проверяет корректность суммы"""
        return isinstance(summa, (int, float)) and summa > 0
    
    @staticmethod
    def validate_number(number):
        """Статический метод: проверяет корректность номера"""
        return isinstance(number, int) and number > 0
    
    def __repr__(self):
        """Перегрузка repr для чека"""
        return f"Check(№{self.number}, {self.datetime}, {self.summa} руб., '{self.product}')"
    
    def __str__(self):
        """Строковое представление для пользователя"""
        return f"Чек №{self.number} | {self.datetime} | {self.summa:.2f} руб. | {self.product}"
    
    def __eq__(self, other):
        """Сравнение чеков по номеру"""
        if isinstance(other, Check):
            return self.number == other.number
        return False


# ==================== КЛАСС ДЛЯ КОЛЛЕКЦИИ ЧЕКОВ ====================
class CheckCollection(Iterator):
    """Класс-коллекция для работы с чеками с поддержкой итератора"""
    
    def __init__(self, filename="data.csv"):
        self._filename = filename
        self._checks = []
        self._index = 0
        self.load_from_file()
    
    def load_from_file(self):
        """Загружает чеки из CSV файла"""
        try:
            with open(self._filename, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    check = Check(
                        number=int(row['number']),
                        datetime_str=row['datetime'],
                        summa=float(row['summa']),
                        product=row['product']
                    )
                    self._checks.append(check)
            print(f"✅ Загружено {len(self._checks)} чеков из {self._filename}")
        except FileNotFoundError:
            print(f"⚠️ Файл {self._filename} не найден. Создаю тестовые данные...")
            self._create_sample_data()
        except Exception as e:
            print(f"❌ Ошибка загрузки: {e}")
    
    def _create_sample_data(self):
        """Создает тестовые данные"""
        sample_checks = [
            Check(101, '2024-01-15 10:30:00', 1250.50, 'Молоко'),
            Check(102, '2024-01-15 11:45:00', 340.00, 'Хлеб'),
            Check(103, '2024-01-16 09:15:00', 2780.00, 'Мясо'),
            Check(104, '2024-01-16 14:20:00', 560.75, 'Сыр'),
            Check(105, '2024-01-17 12:00:00', 1890.00, 'Яблоки'),
            Check(106, '2024-01-17 15:30:00', 430.00, 'Печенье'),
            Check(107, '2024-01-18 10:00:00', 3250.00, 'Рыба'),
            Check(108, '2024-01-18 16:45:00', 890.00, 'Сок')
        ]
        self._checks = sample_checks
        self.save_to_file()
    
    def save_to_file(self):
        """Сохраняет чеки в CSV файл"""
        try:
            with open(self._filename, 'w', encoding='utf-8', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['number', 'datetime', 'summa', 'product'])
                for check in self._checks:
                    writer.writerow([check.number, check.datetime, check.summa, check.product])
            print(f"✅ Сохранено {len(self._checks)} чеков в {self._filename}")
            return True
        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")
            return False
    
    # ========== РЕАЛИЗАЦИЯ ИТЕРАТОРА ==========
    def __iter__(self):
        """Возвращает итератор"""
        self._index = 0
        return self
    
    def __next__(self):
        """Следующий элемент в итерации"""
        if self._index < len(self._checks):
            result = self._checks[self._index]
            self._index += 1
            return result
        raise StopIteration
    
    # ========== ДОСТУП ПО ИНДЕКСУ (ИСПРАВЛЕНО) ==========
    def __getitem__(self, index):
        """Доступ к элементам коллекции по индексу (поддерживает отрицательные индексы)"""
        length = len(self._checks)
        
        if isinstance(index, slice):
            # Обработка среза
            return self._checks[index]
        elif isinstance(index, int):
            # Преобразуем отрицательный индекс в положительный
            if index < 0:
                index = length + index
            
            if 0 <= index < length:
                return self._checks[index]
            raise IndexError(f"Индекс {index} вне диапазона (0-{length-1})")
        raise TypeError("Индекс должен быть целым числом или срезом")
    
    def __len__(self):
        """Возвращает длину коллекции"""
        return len(self._checks)
    
    # ========== ПЕРЕГРУЗКА ОПЕРАТОРОВ ==========
    def __repr__(self):
        """Представление коллекции"""
        return f"CheckCollection({len(self._checks)} чеков)"
    
    def __str__(self):
        """Строковое представление коллекции"""
        if not self._checks:
            return "Коллекция пуста"
        result = f"\n{'='*80}\n"
        result += f"КОЛЛЕКЦИЯ ЧЕКОВ (всего: {len(self._checks)})\n"
        result += f"{'='*80}\n"
        result += f"{'№':<6} {'Дата и время':<20} {'Сумма':<12} {'Товар'}\n"
        result += f"{'-'*80}\n"
        for check in self._checks:
            result += f"{check.number:<6} {check.datetime:<20} {check.summa:<12.2f} {check.product}\n"
        result += f"{'='*80}"
        return result
    
    def __add__(self, other):
        """Объединение двух коллекций"""
        if isinstance(other, CheckCollection):
            new_collection = CheckCollection()
            new_collection._checks = self._checks + other._checks
            return new_collection
        elif isinstance(other, Check):
            new_collection = CheckCollection()
            new_collection._checks = self._checks + [other]
            return new_collection
        raise TypeError("Можно объединять только с CheckCollection или Check")
    
    # ========== МЕТОДЫ СОРТИРОВКИ И ФИЛЬТРАЦИИ ==========
    def sort_by_string(self, field='product', reverse=False):
        """Сортировка по строковому полю"""
        return sorted(self._checks, key=lambda x: getattr(x, field), reverse=reverse)
    
    def sort_by_numeric(self, field='summa', reverse=False):
        """Сортировка по числовому полю"""
        return sorted(self._checks, key=lambda x: getattr(x, field), reverse=reverse)
    
    def filter_by_criteria(self, min_summa=1000):
        """Фильтрация по сумме"""
        return [check for check in self._checks if check.summa > min_summa]
    
    # ========== ГЕНЕРАТОРЫ ==========
    def generate_checks_by_summa(self, min_summa, max_summa=None):
        """Генератор: возвращает чеки в заданном диапазоне сумм"""
        for check in self._checks:
            if check.summa >= min_summa:
                if max_summa is None or check.summa <= max_summa:
                    yield check
    
    def generate_checks_by_product(self, product_name):
        """Генератор: возвращает чеки с определенным товаром"""
        for check in self._checks:
            if check.product.lower() == product_name.lower():
                yield check
    
    def generate_statistics(self):
        """Генератор: статистическая информация о чеках"""
        if not self._checks:
            yield "Коллекция пуста"
            return
        
        total_sum = sum(c.summa for c in self._checks)
        avg_sum = total_sum / len(self._checks)
        
        yield f"Всего чеков: {len(self._checks)}"
        yield f"Общая сумма: {total_sum:.2f} руб."
        yield f"Средняя сумма: {avg_sum:.2f} руб."
        yield f"Максимальная сумма: {max(c.summa for c in self._checks):.2f} руб."
        yield f"Минимальная сумма: {min(c.summa for c in self._checks):.2f} руб."
    
    # ========== СТАТИЧЕСКИЕ МЕТОДЫ ==========
    @staticmethod
    def count_files_in_directory(directory="."):
        """Статический метод: подсчет файлов в директории"""
        try:
            files = [f for f in os.listdir(directory) if os.path.isfile(os.path.join(directory, f))]
            return len(files)
        except Exception as e:
            print(f"Ошибка: {e}")
            return 0
    
    @staticmethod
    def format_summa(summa):
        """Статический метод: форматирование суммы"""
        return f"{summa:,.2f} руб."


# ==================== КЛАСС-НАСЛЕДНИК ====================
class ExtendedCheckCollection(CheckCollection):
    """Расширенная коллекция с дополнительными возможностями"""
    
    def __init__(self, filename="data.csv"):
        super().__init__(filename)
        self._cache = {}  # Кэш для ускорения поиска
    
    def add_check(self, number, datetime_str, summa, product):
        """Добавляет новый чек в коллекцию"""
        try:
            new_check = Check(number, datetime_str, summa, product)
            self._checks.append(new_check)
            self._cache = {}  # Очищаем кэш
            print(f"✅ Чек #{number} добавлен")
            return True
        except Exception as e:
            print(f"❌ Ошибка добавления: {e}")
            return False
    
    def find_by_number(self, number):
        """Поиск чека по номеру (с использованием кэша)"""
        if number in self._cache:
            return self._cache[number]
        
        for check in self._checks:
            if check.number == number:
                self._cache[number] = check
                return check
        return None
    
    def get_total_sum(self):
        """Возвращает общую сумму всех чеков"""
        return sum(c.summa for c in self._checks)
    
    def get_average_sum(self):
        """Возвращает среднюю сумму чека"""
        if not self._checks:
            return 0
        return self.get_total_sum() / len(self._checks)
    
    def generate_daily_report(self):
        """Генератор: отчет по дням"""
        checks_by_date = {}
        for check in self._checks:
            date = check.datetime.split()[0]
            if date not in checks_by_date:
                checks_by_date[date] = []
            checks_by_date[date].append(check)
        
        for date in sorted(checks_by_date.keys()):
            daily_checks = checks_by_date[date]
            daily_sum = sum(c.summa for c in daily_checks)
            yield f"Дата: {date} | Чеков: {len(daily_checks)} | Сумма: {daily_sum:.2f} руб."


# ==================== ОСНОВНАЯ ПРОГРАММА ====================
def main():
    # Часть 1: Работа с файлами (статический метод)
    files_count = ExtendedCheckCollection.count_files_in_directory(".")
    print(f"\n📁 Количество файлов в текущей директории: {files_count}")
    
    # Создаем коллекцию
    collection = ExtendedCheckCollection("data.csv")
    
    # Демонстрация возможностей
    print("\n" + "=" * 80)
    print("ДЕМОНСТРАЦИЯ ВОЗМОЖНОСТЕЙ")
    print("=" * 80)
    
    # 1. Вывод коллекции (__str__)
    print(collection)
    
    # 2. Доступ по индексу (__getitem__) - теперь работает с -1
    if len(collection) > 0:
        print(f"\n📌 Демонстрация доступа по индексу:")
        print(f"   Первый чек (индекс 0): {collection[0]}")
        print(f"   Последний чек (индекс -1): {collection[-1]}")
        if len(collection) >= 5:
            print(f"   Срез [2:5]: {collection[2:5]}")
    else:
        print("\n⚠️ Коллекция пуста, демонстрация доступа по индексу пропущена")
    
    # 3. Итератор
    if len(collection) > 0:
        print(f"\n📌 Демонстрация итератора:")
        count = 0
        for check in collection:
            if count >= 3:
                break
            print(f"   {check}")
            count += 1
    else:
        print("\n⚠️ Коллекция пуста, демонстрация итератора пропущена")
    
    # 4. Сортировки
    if len(collection) > 0:
        print(f"\n📌 Сортировка по названию товара:")
        sorted_by_product = collection.sort_by_string('product')
        count = 0
        for check in sorted_by_product:
            if count >= 3:
                break
            print(f"   {check}")
            count += 1
        
        print(f"\n📌 Сортировка по сумме (убывание):")
        sorted_by_summa = collection.sort_by_numeric('summa', reverse=True)
        count = 0
        for check in sorted_by_summa:
            if count >= 3:
                break
            print(f"   {check}")
            count += 1
        
        # 5. Фильтрация
        print(f"\n📌 Фильтрация (сумма > 1000 руб.):")
        filtered = collection.filter_by_criteria(1000)
        for check in filtered:
            print(f"   {check}")
        
        # 6. Генераторы
        print(f"\n📌 Генератор: чеки с суммой от 500 до 1500 руб.:")
        for check in collection.generate_checks_by_summa(500, 1500):
            print(f"   {check}")
        
        print(f"\n📌 Генератор: статистика")
        for stat in collection.generate_statistics():
            print(f"   {stat}")
        
        # 7. Новые методы в наследнике
        print(f"\n📌 Расширенные возможности:")
        print(f"   Общая сумма всех чеков: {collection.get_total_sum():.2f} руб.")
        print(f"   Средняя сумма чека: {collection.get_average_sum():.2f} руб.")
        
        print(f"\n📌 Поиск чека по номеру (с кэшированием):")
        check_found = collection.find_by_number(107)
        if check_found:
            print(f"   Найден: {check_found}")
        
        print(f"\n📌 Дневной отчет (генератор):")
        for report_line in collection.generate_daily_report():
            print(f"   {report_line}")
        
        # 8. Добавление нового чека
        print(f"\n📌 Добавление нового чека:")
        collection.add_check(109, '2024-01-19 13:30:00', 750.00, 'Кофе')
        if len(collection) > 0:
            print(f"   {collection[-1]}")
    
    # 9. Статические методы
    print(f"\n📌 Статические методы:")
    print(f"   Форматирование суммы 1234.56: {CheckCollection.format_summa(1234.56)}")
    print(f"   Валидация суммы 100: {Check.validate_summa(100)}")
    print(f"   Валидация суммы -50: {Check.validate_summa(-50)}")
    print(f"   Общее количество созданных чеков: {Check.get_total_checks_count()}")
    
    # Сохраняем изменения
    if len(collection) > 0:
        print(f"\n💾 Сохранение данных...")
        collection.save_to_file()
    
    print("\n" + "=" * 80)
    print("ПРОГРАММА ЗАВЕРШИЛА РАБОТУ")
    print("=" * 80)


# Запуск программы
if __name__ == "__main__":
    main()
def new_feature():
    print("Новая функция в ветке feature-branch")