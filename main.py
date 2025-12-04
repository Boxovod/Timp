import tkinter as tk
from tkinter import ttk
import random

# ====== Graph с обработкой ошибок ======
class Graph:
    def __init__(self, filename="place.txt"):
        self.points = []
        self.distances = {}
        self.valid = True
        self.read_from_file(filename)

    def read_from_file(self, filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                lines = [line.strip() for line in f.readlines()]
            if '' not in lines:
                print("Ошибка: в place.txt нет пустой строки между списком районов и расстояниями!")
                self.valid = False
                return
            sep = lines.index('')
            self.points = [line for line in lines[:sep] if line]
            for line in lines[sep+1:]:
                if not line:
                    continue
                parts = line.split(",")
                if len(parts) == 3:
                    a, b, dist = parts[0], parts[1], int(parts[2])
                    self.distances[(a, b)] = dist
                    self.distances[(b, a)] = dist
        except Exception as e:
            print("Ошибка чтения или структуры файла place.txt:", e)
            self.points, self.distances = [], {}
            self.valid = False

    def get_points(self):
        return self.points

    def get_distance(self, a, b):
        return self.distances.get((a, b), 0)

# ==== Автомобили ====
def create_cars_file():
    cars_data = """Toyota Corolla,Эконом,5
Hyundai Solaris,Эконом,3
Kia Rio,Эконом,4
Skoda Octavia,Комфорт,2
Volkswagen Passat,Комфорт,1
BMW 3 Series,Комфорт,3
Mercedes E-Class,Люкс,1
Audi A6,Люкс,2
Lexus ES,Люкс,1
Toyota Supra 2.9 TDI,Люкс,1"""
    with open("cars.txt", "w", encoding="utf-8") as file:
        file.write(cars_data)

def finish():
    win.destroy()

def load_cars_from_file():
    cars = []
    try:
        with open("cars.txt", "r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    car_data = line.strip().split(',')
                    if len(car_data) == 3:
                        cars.append({
                            'model': car_data[0],
                            'class': car_data[1],
                            'available': int(car_data[2])
                        })
                    else:
                        print(f"Ошибка строки в cars.txt: {line}")
    except Exception as e:
        print("Ошибка чтения cars.txt:", e)
    return cars

def update_cars_display(event=None):
    selected_class = combobox_for_class_of_car.get()
    available_count = 0
    car_models = []
    for car in cars_data:
        if car['class'] == selected_class and car['available'] > 0:
            available_count += car['available']
            car_models.append(car['model'])
    cars_count_label.config(text=f"Доступно машин: {available_count}")
    available_cars_text.config(state='normal')
    available_cars_text.delete(1.0, tk.END)
    for car in cars_data:
        if car['class'] == selected_class and car['available'] > 0:
            available_cars_text.insert(tk.END, f"{car['model']} - {car['available']} шт.\n")
    available_cars_text.config(state='disabled')
    combobox_car_model['values'] = car_models if car_models else ["Нет доступных машин"]
    if car_models:
        combobox_car_model.current(0)
    else:
        combobox_car_model.set("")

def create_application():
    print("create_application начата")
    try:
        global cars_data, combobox_for_class_of_car, cars_count_label, available_cars_text
        global combobox_point_a, combobox_point_b, combobox_car_model
        global pb, find_all, time_in_way, arrive_end, graph, btn_create

        # Удаляем кнопку "Создать заявку"
        btn_create.grid_remove()

        cars_data = load_cars_from_file()
        if not cars_data:
            print("Нет данных cars_data!")
        graph = Graph("place.txt")
        if not graph.valid or not graph.get_points():
            print("Граф невалиден или пустой список точек!")
            err_label = tk.Label(win, text="Ошибка данных! Проверьте place.txt", fg="red", font=("Arial", 14))
            err_label.grid(row=1, column=1)
            return


        win.grid_columnconfigure(0, minsize=315)
        win.grid_columnconfigure(1, minsize=315)
        win.grid_columnconfigure(2, minsize=315)
        vert_pad = 10

        # 1-й столбец
        label = tk.Label(win, text="Выберите класс машины", font=("Arial", 12))
        label.grid(row=1, column=0, sticky='wens', padx=37, pady=(20, vert_pad))
        class_of_car = ["Эконом", "Комфорт", "Люкс"]
        combobox_for_class_of_car = ttk.Combobox(win, values=class_of_car, font=("Arial", 11), width=23)
        combobox_for_class_of_car.set("Эконом")
        combobox_for_class_of_car.grid(row=2, column=0, sticky='wens', padx=37, pady=(0, vert_pad), ipady=2)
        cars_count_label = tk.Label(win, text="Доступно машин: 0", fg="blue", font=("Arial", 10))
        cars_count_label.grid(row=3, column=0, sticky='wens', padx=37, pady=(0, vert_pad))
        available_cars_label = tk.Label(win, text="Доступные машины:", font=("Arial", 10, "italic"))
        available_cars_label.grid(row=4, column=0, sticky='w', padx=37, pady=(0, vert_pad-3))
        available_cars_text = tk.Text(win, height=3, width=32, font=("Arial", 10))
        available_cars_text.grid(row=5, column=0, sticky='wens', padx=37, pady=(0, vert_pad))
        available_cars_text.config(state='disabled')
        car_model_label = tk.Label(win, text="Модель", font=("Arial", 11))
        car_model_label.grid(row=6, column=0, sticky='wens', padx=37, pady=(0, vert_pad-3))
        combobox_car_model = ttk.Combobox(win, values=[], width=25, font=("Arial", 11))
        combobox_car_model.grid(row=7, column=0, sticky='wens', padx=37, pady=(0, vert_pad-3))
        points_list = graph.get_points()
        point_a_label = tk.Label(win, text="Точка отправления", font=("Arial", 11))
        point_a_label.grid(row=8, column=0, sticky='wens', padx=37, pady=(0, vert_pad-3))
        combobox_point_a = ttk.Combobox(win, values=points_list, width=25, font=("Arial", 11))
        combobox_point_a.grid(row=9, column=0, sticky='wens', padx=37, pady=(0, vert_pad-3))
        combobox_point_a.current(0)
        point_b_label = tk.Label(win, text="Точка прибытия", font=("Arial", 11))
        point_b_label.grid(row=10, column=0, sticky='wens', padx=37, pady=(0, vert_pad-3))
        combobox_point_b = ttk.Combobox(win, values=points_list, width=25, font=("Arial", 11))
        combobox_point_b.grid(row=11, column=0, sticky='wens', padx=37, pady=(0, vert_pad-3))
        combobox_point_b.current(1)
        distance_label = tk.Label(win, text="Расстояние: -", font=("Arial", 11))
        distance_label.grid(row=12, column=0, sticky='w', padx=37, pady=(0, vert_pad-3))
        output_price = tk.Text(win, height=2, width=32, font=("Arial", 10))
        output_price.grid(row=13, column=0, sticky='wens', padx=37, pady=(0, vert_pad-3))
        output_time = tk.Text(win, height=2, width=32, font=("Arial", 10))
        output_time.grid(row=14, column=0, sticky='wens', padx=37, pady=(0, vert_pad-3))
        btn_exit = tk.Button(win, text="Выйти из программы", command=finish, font=("Arial", 11), width=21)
        btn_exit.grid(row=15, column=0, sticky='sew', padx=37, pady=(vert_pad, 13))

        car_price_coeff = {
            'Toyota Corolla': 1.00,
            'Hyundai Solaris': 1.05,
            'Kia Rio': 1.08,
            'Skoda Octavia': 1.15,
            'Volkswagen Passat': 1.20,
            'BMW 3 Series': 1.30,
            'Mercedes E-Class': 1.35,
            'Audi A6': 1.33,
            'Lexus ES': 1.40,
            'Toyota Supra 2.9 TDI': 1.55
        }

        def update_distance(event=None):
            a = combobox_point_a.get()
            b = combobox_point_b.get()
            dist = graph.get_distance(a, b)
            distance_label.config(text=f"Расстояние: {dist} км")
            update_price(dist)

        def update_price(distance):
            selected_class = combobox_for_class_of_car.get()
            car_model = combobox_car_model.get()
            base = {"Эконом": 60, "Комфорт": 100, "Люкс": 200}.get(selected_class, 100)
            coeff = car_price_coeff.get(car_model, 1.0)
            price = int((base + distance * 12) * coeff)
            output_price.config(state='normal')
            output_price.delete(1.0, tk.END)
            output_price.insert(tk.END, f'Расчётная стоимость поездки: {price} рублей')
            output_price.config(state='disabled')
            timev = 5 + int(distance * 2.7)
            output_time.config(state='normal')
            output_time.delete(1.0, tk.END)
            output_time.insert(tk.END, f'Расчётное время поездки: {timev} минут(ы)')
            output_time.config(state='disabled')

        combobox_point_a.bind('<<ComboboxSelected>>', update_distance)
        combobox_point_b.bind('<<ComboboxSelected>>', update_distance)
        combobox_for_class_of_car.bind('<<ComboboxSelected>>', lambda event: [update_cars_display(), update_price(graph.get_distance(combobox_point_a.get(), combobox_point_b.get()))])
        combobox_car_model.bind('<<ComboboxSelected>>', lambda event: update_price(graph.get_distance(combobox_point_a.get(), combobox_point_b.get())))
        update_cars_display()
        update_distance()

        # ---- 2 столбец: Анимация ----
        pb = ttk.Progressbar(win, orient="horizontal", length=140, mode="determinate", maximum=100)
        pb.grid(row=2, column=1, pady=13, padx=30, sticky='wens')
        find_all = tk.Text(win, height=2, width=24, font=("Arial", 10))
        find_all.grid(row=3, column=1, sticky='wen', padx=30, pady=11)
        time_in_way = tk.Text(win, height=2, width=24, font=("Arial", 10))
        time_in_way.grid(row=4, column=1, sticky='wen', padx=30, pady=11)
        arrive_end = tk.Text(win, height=3, width=24, font=("Arial", 10))
        arrive_end.grid(row=5, column=1, sticky='wens', padx=30, pady=18)

        def start_driver_search():
            find_all.config(state='normal')
            find_all.delete(1.0, tk.END)
            find_all.insert(tk.END, 'Идёт поиск водителя…')
            find_all.config(state='disabled')
            time_in_way.config(state='normal')
            time_in_way.delete(1.0, tk.END)
            time_in_way.config(state='disabled')
            arrive_end.config(state='normal')
            arrive_end.delete(1.0, tk.END)
            arrive_end.config(state='disabled')
            pb['value'] = 0
            pb.grid()
            driver_wait = random.randint(10, 20)
            def animate_search(i=0):
                if i < driver_wait * 10:
                    pb['value'] = int(100 * i / (driver_wait * 10))
                    win.after(100, animate_search, i + 1)
                else:
                    pb['value'] = 100
                    pb.grid_remove()
                    show_driver_found()
            animate_search()

        def show_driver_found():
            initials = random.choice(['Иванов И.И.','Петров П.П.','Сидоров С.С.'])
            find_all.config(state='normal')
            find_all.delete(1.0, tk.END)
            find_all.insert(tk.END, f"Водитель найден!\n{initials}")
            find_all.config(state='disabled')
            win.after(900, start_trip_sim)

        def start_trip_sim():
            duration = random.randint(10, 20)
            duration_sec = duration
            time_in_way.config(state='normal')
            time_in_way.delete(1.0, tk.END)
            time_in_way.config(state='disabled')
            arrive_end.config(state='normal')
            arrive_end.delete(1.0, tk.END)
            arrive_end.config(state='disabled')
            pb['value'] = 0
            pb.grid()
            def animate_trip(i=0):
                if i <= duration_sec * 10:
                    pb['value'] = int(100 * i / (duration_sec * 10))
                    seconds = int(i*1.8)
                    time_in_way.config(state='normal')
                    time_in_way.delete(1.0, tk.END)
                    time_in_way.insert(tk.END, f"В пути: {seconds} сек")
                    time_in_way.config(state='disabled')
                    win.after(100, animate_trip, i + 1)
                else:
                    pb['value'] = 100
                    pb.grid_remove()
                    time_in_way.config(state='normal')
                    time_in_way.delete(1.0, tk.END)
                    time_in_way.insert(tk.END, f"Время в пути: {duration*2} сек")
                    time_in_way.config(state='disabled')
                    show_arrival(duration)
            animate_trip()

        def show_arrival(duration):
            a = combobox_point_a.get()
            b = combobox_point_b.get()
            dist = graph.get_distance(a, b)
            selected_class = combobox_for_class_of_car.get()
            car_model = combobox_car_model.get()
            base = {"Эконом": 60, "Комфорт": 100, "Люкс": 200}.get(selected_class, 100)
            coeff = car_price_coeff.get(car_model, 1.0)
            price = int((base + dist * 12) * coeff)
            arrive_end.config(state='normal')
            arrive_end.delete(1.0, tk.END)
            arrive_end.insert(tk.END, f"Вы прибыли к месту назначения!\nК оплате: {price} руб.")
            arrive_end.config(state='disabled')

        # 3-й столбец
        text_for_mark = tk.Message(win, text="Оставить много звёзд водителю", width=215, font=("Arial", 11))
        text_for_mark.grid(row=1, column=2, sticky='n', padx=8, pady=32)
        mark_for_driver = [5, 4, 3, 2, 1]
        mark_driver = ttk.Combobox(win, values=mark_for_driver, width=5, font=("Arial", 11))
        mark_driver.grid(row=2, column=2, sticky='wens', padx=42, pady=11)

        start_driver_search()
        print("create_application завершена")
    except Exception as e:
        print("Ошибка в create_application:", e)

# ========== Запуск ==========
create_cars_file()
win = tk.Tk()
win.title("Tkinter test")
win.geometry("1000x850")
btn_create = tk.Button(win, text="Создать заявку на поездку", width=32, height=4, font=("Arial", 13), command=create_application)
btn_create.grid(row=0, column=1, pady=40)
win.mainloop()
