import os
import csv
from datetime import datetime
from collections.abc import Iterator


# ==================== Базовый класс транспортного средства ====================
class Vehicle:
    """Базовый класс для всех транспортных средств"""

    def __init__(self, number_plate, brand):
        self._number_plate = number_plate
        self._brand = brand

    @property
    def number_plate(self):
        return self._number_plate

    @property
    def brand(self):
        return self._brand

    def __setattr__(self, name, value):
        """Перегрузка __setattr__ для контроля записи свойств"""
        if name in ['_number_plate', '_brand']:
            if not value or not isinstance(value, str):
                raise ValueError(f"Значение {name} должно быть непустой строкой")
        super().__setattr__(name, value)

    def __repr__(self):
        return f"Vehicle(number_plate='{self._number_plate}', brand='{self._brand}')"

    def __str__(self):
        return f"{self._brand} с номером {self._number_plate}"

    @staticmethod
    def validate_number_plate(plate):
        """Статический метод для проверки номера автомобиля"""
        return len(plate) >= 6 and any(c.isdigit() for c in plate)


# ==================== Класс автомобиля (наследование) ====================
class Car(Vehicle):
    """Класс автомобиля с дополнительной информацией о поездках"""

    def __init__(self, car_id, date_time, number_plate, brand):
        super().__init__(number_plate, brand)
        self._car_id = car_id
        self._date_time = date_time if isinstance(date_time, datetime) else datetime.strptime(date_time,
                                                                                              '%Y-%m-%d %H:%M:%S')
        self._trip_count = 1

    @property
    def car_id(self):
        return self._car_id

    @property
    def date_time(self):
        return self._date_time

    @property
    def trip_count(self):
        return self._trip_count

    def __setattr__(self, name, value):
        """Перегрузка __setattr__ с проверками для Car"""
        if name == '_car_id':
            if not isinstance(value, int) or value <= 0:
                raise ValueError("ID автомобиля должен быть положительным целым числом")
        elif name == '_date_time':
            if not isinstance(value, datetime):
                raise ValueError("Дата и время должны быть объектом datetime")
        elif name == '_trip_count':
            if not isinstance(value, int) or value < 0:
                raise ValueError("Кол-во поездок должно быть неотрицательным целым числом")
        super().__setattr__(name, value)

    def increment_trips(self):
        """Увеличить счетчик поездок"""
        self._trip_count += 1

    def __repr__(self):
        return f"Car(id={self._car_id}, date='{self._date_time.strftime('%Y-%m-%d %H:%M:%S')}', plate='{self._number_plate}', brand='{self._brand}', trips={self._trip_count})"

    def __str__(self):
        return f"Автомобиль {self._brand} (№{self._number_plate}), поездка #{self._car_id}: {self._date_time.strftime('%d.%m.%Y %H:%M')}"


# ==================== Класс коллекции (реализует итератор) ====================
class CarCollection(Iterator):
    """Коллекция автомобилей с поддержкой итератора и доступа по индексу"""

    def __init__(self):
        self._cars = []
        self._current_index = 0

    def add_car(self, car):
        """Добавить автомобиль в коллекцию"""
        if not isinstance(car, Car):
            raise TypeError("Можно добавлять только объекты типа Car")
        self._cars.append(car)

    def __getitem__(self, index):
        """Доступ к элементам коллекции по индексу (включая отрицательные)"""
        if isinstance(index, slice):
            return self._cars[index]
        if not isinstance(index, int):
            raise TypeError("Индекс должен быть целым числом")

        # Обработка отрицательных индексов
        if index < 0:
            index = len(self._cars) + index

        if index < 0 or index >= len(self._cars):
            raise IndexError("Индекс вне диапазона")
        return self._cars[index]

    def __len__(self):
        return len(self._cars)

    def __iter__(self):
        """Инициализация итератора"""
        self._current_index = 0
        return self

    def __next__(self):
        """Следующий элемент для итератора"""
        if self._current_index >= len(self._cars):
            raise StopIteration
        car = self._cars[self._current_index]
        self._current_index += 1
        return car

    def __repr__(self):
        return f"CarCollection(cars={self._cars})"

    def __str__(self):
        return f"Коллекция из {len(self._cars)} автомобилей"

    @staticmethod
    def from_csv_file(filename):
        """Статический метод для загрузки коллекции из CSV файла"""
        collection = CarCollection()
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    car = Car(
                        car_id=int(row['№']),
                        date_time=row['дата и время'],
                        number_plate=row['номерной знак'],
                        brand=row['марка автомобиля']
                    )
                    collection.add_car(car)
            print(f"Загружено {len(collection)} записей из файла '{filename}'")
        except FileNotFoundError:
            print(f"Файл '{filename}' не найден!")
        except Exception as e:
            print(f"Ошибка при чтении файла: {e}")
        return collection

    # Генератор 1: генерация автомобилей по бренду
    def cars_by_brand(self, brand):
        """Генератор автомобилей определенной марки"""
        for car in self._cars:
            if car.brand.lower() == brand.lower():
                yield car

    # Генератор 2: генерация автомобилей по диапазону дат
    def cars_by_date_range(self, start_date, end_date):
        """Генератор автомобилей в диапазоне дат"""
        for car in self._cars:
            if start_date <= car.date_time <= end_date:
                yield car

    # Генератор 3: генерация автомобилей с ID больше заданного
    def cars_with_id_greater_than(self, min_id):
        """Генератор автомобилей с ID больше указанного"""
        for car in self._cars:
            if car.car_id > min_id:
                yield car

    def sort_by_string_field(self, field_name):
        """Сортировка по строковому полю"""
        if field_name == 'brand':
            return sorted(self._cars, key=lambda x: x.brand)
        elif field_name == 'number_plate':
            return sorted(self._cars, key=lambda x: x.number_plate)
        else:
            raise ValueError(f"Неподдерживаемое поле: {field_name}")

    def sort_by_numeric_field(self):
        """Сортировка по числовому полю (ID)"""
        return sorted(self._cars, key=lambda x: x.car_id)

    def filter_by_criteria(self, min_id):
        """Фильтрация по критерию (ID > min_id)"""
        return [car for car in self._cars if car.car_id > min_id]

    def save_to_csv(self, filename):
        """Сохранить коллекцию в CSV файл"""
        try:
            with open(filename, 'w', encoding='utf-8', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['№', 'дата и время', 'номерной знак', 'марка автомобиля'])
                for car in self._cars:
                    writer.writerow([
                        car.car_id,
                        car.date_time.strftime('%Y-%m-%d %H:%M:%S'),
                        car.number_plate,
                        car.brand
                    ])
            print(f"Данные успешно сохранены в файл '{filename}'")
            return True
        except Exception as e:
            print(f"Ошибка при сохранении файла: {e}")
            return False


# ==================== Класс для работы с директориями ====================
class DirectoryManager:
    """Класс для управления директориями"""

    def __init__(self, directory_name):
        self.directory_name = directory_name

    @staticmethod
    def count_files(directory_name):
        """Статический метод для подсчета файлов в директории"""
        try:
            if not os.path.exists(directory_name):
                print(f"Директория '{directory_name}' не существует!")
                return 0

            files = [f for f in os.listdir(directory_name)
                     if os.path.isfile(os.path.join(directory_name, f))]
            count = len(files)
            print(f"Количество файлов в директории '{directory_name}': {count}")
            return count
        except Exception as e:
            print(f"Ошибка при чтении директории: {e}")
            return 0

    def __repr__(self):
        return f"DirectoryManager(directory='{self.directory_name}')"


# ==================== Функция для создания примера файла ====================
def create_sample_data(filename):
    """Создание примера файла data.csv для тестирования"""
    sample_data = [
        [1, '2024-01-15 10:30:00', 'А123БВ', 'Toyota'],
        [2, '2024-02-20 14:45:00', 'В456ГД', 'BMW'],
        [3, '2024-03-10 09:15:00', 'С789ЕЖ', 'Mercedes'],
        [4, '2024-04-05 16:20:00', 'М012ЗИ', 'Audi'],
        [5, '2024-05-12 11:00:00', 'К345ЛМ', 'Hyundai'],
        [6, '2024-06-18 13:30:00', 'Н678ОП', 'Kia'],
        [7, '2024-07-25 15:45:00', 'Р901СТ', 'Volkswagen'],
    ]

    try:
        with open(filename, 'w', encoding='utf-8', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['№', 'дата и время', 'номерной знак', 'марка автомобиля'])
            writer.writerows(sample_data)
        print(f"Создан пример файла '{filename}' с {len(sample_data)} записями")
        return True
    except Exception as e:
        print(f"Ошибка при создании файла: {e}")
        return False


# ==================== Функция отображения данных ====================
def display_cars(cars, title="Данные"):
    """Отображение списка автомобилей в табличном формате"""
    if not cars:
        print("Нет данных для отображения")
        return

    print(f"\n{title}:")
    print("-" * 100)
    print(f"{'№':<5} {'Дата и время':<20} {'Номерной знак':<15} {'Марка автомобиля':<15} {'Поездок':<8}")
    print("-" * 100)

    for car in cars:
        print(f"{car.car_id:<5} "
              f"{car.date_time.strftime('%Y-%m-%d %H:%M:%S'):<20} "
              f"{car.number_plate:<15} "
              f"{car.brand:<15} "
              f"{car.trip_count:<8}")
    print("-" * 100)


# ==================== Основная функция ====================
def main():
    print("=" * 60)
    print("Программа для работы с данными об автомобилях (ООП версия)")
    print("=" * 60)

    # Задание 1: Подсчет файлов в директории
    print("\n--- Задание 1: Работа с директорией ---")
    dir_manager = DirectoryManager("forLab3")
    DirectoryManager.count_files("forLab3")
    print(f"Объект менеджера: {repr(dir_manager)}")

    # Загрузка данных из CSV
    csv_filename = "data.csv"
    if not os.path.exists(csv_filename):
        print(f"\nФайл '{csv_filename}' не найден. Создаю пример данных...")
        create_sample_data(csv_filename)

    # Загрузка коллекции с использованием статического метода
    cars_collection = CarCollection.from_csv_file(csv_filename)

    if len(cars_collection) == 0:
        print("Нет данных для работы. Программа завершена.")
        return

    # Демонстрация repr и str
    print("\n--- Демонстрация repr и str ---")
    first_car = cars_collection[0]
    print(f"repr: {repr(first_car)}")
    print(f"str: {str(first_car)}")
    print(f"Коллекция: {cars_collection}")

    # Задание 2.1: Сортировка по строковому полю (бренд)
    print("\n--- Задание 2.1: Сортировка по строковому полю (марка автомобиля) ---")
    sorted_by_brand = cars_collection.sort_by_string_field('brand')
    display_cars(sorted_by_brand, "Отсортировано по марке автомобиля")

    # Задание 2.2: Сортировка по числовому полю (ID)
    print("\n--- Задание 2.2: Сортировка по числовому полю (№) ---")
    sorted_by_id = cars_collection.sort_by_numeric_field()
    display_cars(sorted_by_id, "Отсортировано по номеру")

    # Задание 2.3: Фильтрация по критерию
    print("\n--- Задание 2.3: Фильтрация по критерию (№ > 3) ---")
    filtered_cars = cars_collection.filter_by_criteria(3)
    display_cars(filtered_cars, "Автомобили с номером > 3")

    # Демонстрация итератора
    print("\n--- Демонстрация работы итератора ---")
    print("Перебор всех автомобилей через итератор:")
    for i, car in enumerate(cars_collection):
        print(f"  {i + 1}. {car}")

    # Демонстрация доступа по индексу
    print("\n--- Демонстрация доступа по индексу (__getitem__) ---")
    if len(cars_collection) > 0:
        print(f"Первый автомобиль: {cars_collection[0]}")
        print(f"Последний автомобиль: {cars_collection[-1]}")
        print(f"Первые 3 автомобиля: {len(cars_collection[:3])} шт.")

    # Демонстрация генераторов
    print("\n--- Демонстрация работы генераторов ---")

    # Генератор 1: по бренду
    print("\nГенератор: автомобили марки Toyota")
    toyota_cars = list(cars_collection.cars_by_brand("Toyota"))
    if toyota_cars:
        for car in toyota_cars:
            print(f"  {car}")
    else:
        print("  Автомобили Toyota не найдены")

    # Генератор 2: по диапазону дат
    print("\nГенератор: автомобили в диапазоне дат (февраль-апрель 2024)")
    start_date = datetime(2024, 2, 1)
    end_date = datetime(2024, 4, 30)
    date_cars = list(cars_collection.cars_by_date_range(start_date, end_date))
    if date_cars:
        for car in date_cars:
            print(f"  {car}")
    else:
        print("  Автомобили в указанном диапазоне дат не найдены")

    # Генератор 3: по ID
    print("\nГенератор: автомобили с ID > 4")
    id_cars = list(cars_collection.cars_with_id_greater_than(4))
    if id_cars:
        for car in id_cars:
            print(f"  {car}")
    else:
        print("  Автомобили с ID > 4 не найдены")

    # Добавление новой записи и демонстрация __setattr__
    print("\n--- Добавление новой записи (демонстрация __setattr__) ---")
    new_car = Car(8, '2024-08-20 09:30:00', 'Т456УК', 'Renault')

    # Демонстрация защиты свойств через __setattr__
    try:
        print("Попытка установить некорректный ID...")
        new_car._car_id = -5  # Это вызовет ошибку
    except ValueError as e:
        print(f"  Ошибка: {e}")

    try:
        print("Попытка установить пустой номер...")
        new_car._number_plate = ""
    except ValueError as e:
        print(f"  Ошибка: {e}")

    # Добавляем корректный автомобиль
    cars_collection.add_car(new_car)
    print(f"Добавлен новый автомобиль: {new_car}")

    # Демонстрация статического метода
    print("\n--- Демонстрация статического метода ---")
    test_plate = "А123БВ"
    is_valid = Vehicle.validate_number_plate(test_plate)
    print(f"Номер '{test_plate}' валидный? {is_valid}")

    # Сохранение данных
    print("\n--- Сохранение данных в файл ---")
    cars_collection.save_to_csv(csv_filename)

    print("\n" + "=" * 60)
    print("Программа успешно завершена!")
    print("=" * 60)


if __name__ == "__main__":
    main()