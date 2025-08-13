# main.py
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import pandas as pd
import signal
import sys
import threading
import time
import calculator



class HeatRecoveryGUI:
    """Графический интерфейс для калькулятора утилизатора тепла"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Калькулятор утилизатора тепла")
        self.root.geometry("1500x1080")
        
        # Создаем калькулятор
        self.calculator = calculator.HeatRecoveryCalculator()
        
        # Создаем основной фрейм
        self.main_frame = ttk.Frame(root, padding="10")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Конфигурируем сетку
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        self.main_frame.columnconfigure(1, weight=1)
        self.main_frame.rowconfigure(2, weight=1)
        
        # Создаем элементы управления
        self.create_control_panel()
        
        # Создаем графики
        self.create_plots()
        
        # Привязываем обработчики клавиш
        self.setup_keyboard_intercept()
        
        # Запускаем расчет
        self.update_calculation()
    
    def setup_keyboard_intercept(self):
        """Настройка перехвата клавиш"""
        # Привязываем события клавиш к окну
        self.root.bind('<KeyPress>', self.on_key_press)
        self.root.focus_set()  # Устанавливаем фокус на главное окно
        
        # Также можем привязать к конкретным элементам
        self.G_v_entry.bind('<KeyPress>', self.on_key_press)
        self.t_t1_entry.bind('<KeyPress>', self.on_key_press)
        
    def on_key_press(self, event):
        """Обработка нажатий клавиш"""
        key = event.keysym
        
        # Перехватываем F5 и F3
        if key == 'F5':
            print("Нажата клавиша F5 - обновление расчета")
            self.update_calculation()
            return "break"  # Предотвращаем дальнейшую обработку
            
        elif key == 'F3':
            print("Нажата клавиша F3 - сброс параметров")
            self.reset_parameters()
            return "break"  # Предотвращаем дальнейшую обработку
            
        elif key == 'Escape':
            print("Нажата клавиша Escape - выход из программы")
            self.root.quit()
            return "break"
            
        return None  # Позволяет обработке продолжиться
    
    def create_control_panel(self):
        """Создание панели управления"""
        # Панель управления
        control_frame = ttk.LabelFrame(self.main_frame, text="Параметры", padding="10")
        control_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Группа параметров
        param_frame = ttk.Frame(control_frame)
        param_frame.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Расход воздуха
        ttk.Label(param_frame, text="Расход воздуха (м³/ч):").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.G_v_var = tk.DoubleVar(value=self.calculator.G_v)
        self.G_v_entry = ttk.Entry(param_frame, textvariable=self.G_v_var, width=10)
        self.G_v_entry.grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Температура удаляемого воздуха
        ttk.Label(param_frame, text="Температура удаляемого воздуха (°C):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.t_t1_var = tk.DoubleVar(value=self.calculator.t_t1)
        self.t_t1_entry = ttk.Entry(param_frame, textvariable=self.t_t1_var, width=10)
        self.t_t1_entry.grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Влажность удаляемого воздуха
        ttk.Label(param_frame, text="Влажность удаляемого воздуха:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)
        self.x1_var = tk.DoubleVar(value=self.calculator.x1)
        self.x1_entry = ttk.Entry(param_frame, textvariable=self.x1_var, width=10)
        self.x1_entry.grid(row=2, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Площадь теплообменной поверхности
        ttk.Label(param_frame, text="Площадь теплообменной поверхности (м²):").grid(row=3, column=0, sticky=tk.W, padx=5, pady=2)
        self.F_var = tk.DoubleVar(value=self.calculator.F)
        self.F_entry = ttk.Entry(param_frame, textvariable=self.F_var, width=10)
        self.F_entry.grid(row=3, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Размеры
        size_frame = ttk.Frame(control_frame)
        size_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=20)
        
        ttk.Label(size_frame, text="Размеры:", font=('Arial', 10, 'bold')).grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))
        
        ttk.Label(size_frame, text="Фронтальное сечение (м²):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.f_fron_var = tk.DoubleVar(value=self.calculator.f_fron)
        self.f_fron_entry = ttk.Entry(size_frame, textvariable=self.f_fron_var, width=10)
        self.f_fron_entry.grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(size_frame, text="Глубина (м):").grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)
        self.l_var = tk.DoubleVar(value=self.calculator.l)
        self.l_entry = ttk.Entry(size_frame, textvariable=self.l_var, width=10)
        self.l_entry.grid(row=2, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(size_frame, text="Оребрение (мм):").grid(row=3, column=0, sticky=tk.W, padx=5, pady=2)
        self.d_oreb_var = tk.DoubleVar(value=self.calculator.d_oreb)
        self.d_oreb_entry = ttk.Entry(size_frame, textvariable=self.d_oreb_var, width=10)
        self.d_oreb_entry.grid(row=3, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(size_frame, text="Живое сечение (м²):").grid(row=4, column=0, sticky=tk.W, padx=5, pady=2)
        self.f_ud_var = tk.DoubleVar(value=self.calculator.f_ud)
        self.f_ud_entry = ttk.Entry(size_frame, textvariable=self.f_ud_var, width=10)
        self.f_ud_entry.grid(row=4, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(size_frame, text="Эквивалентный диаметр (м):").grid(row=5, column=0, sticky=tk.W, padx=5, pady=2)
        self.D_eqv_var = tk.DoubleVar(value=self.calculator.D_eqv)
        self.D_eqv_entry = ttk.Entry(size_frame, textvariable=self.D_eqv_var, width=10)
        self.D_eqv_entry.grid(row=5, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Кнопка обновления
        update_btn = ttk.Button(control_frame, text="Обновить расчет", command=self.update_calculation)
        update_btn.grid(row=0, column=2, padx=10, pady=10)
        
        # Кнопка сброса
        reset_btn = ttk.Button(control_frame, text="Сбросить параметры", command=self.reset_parameters)
        reset_btn.grid(row=0, column=3, padx=10, pady=10)
        
        # Информация о клавишах
        info_frame = ttk.Frame(control_frame)
        info_frame.grid(row=1, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(10, 0))
        ttk.Label(info_frame, text="Клавиши: F5 - обновить, F3 - сброс, Esc - выход", foreground="blue").grid(row=0, column=0, sticky=tk.W)
    
    def create_plots(self):
        """Создание графиков"""
        # Создаем фрейм для графиков
        plot_frame = ttk.Frame(self.main_frame)
        plot_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        plot_frame.columnconfigure(0, weight=1)
        plot_frame.rowconfigure(0, weight=1)
        
        # Создаем matplotlib figure
        self.fig, ((self.ax1, self.ax2), (self.ax3, self.ax4)) = plt.subplots(2, 2, figsize=(12, 8))
        self.fig.tight_layout(pad=3.0)
        
        # Создаем canvas для matplotlib
        self.canvas = FigureCanvasTkAgg(self.fig, plot_frame)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
    
    def update_calculation(self):
        """Обновление расчетов и графиков"""
        try:
            # Получаем текущие параметры
            self.calculator.G_v = self.G_v_var.get()
            self.calculator.t_t1 = self.t_t1_var.get()
            self.calculator.x1 = self.x1_var.get()
            self.calculator.F = self.F_var.get()
            self.calculator.f_fron = self.f_fron_var.get()
            self.calculator.l = self.l_var.get()
            self.calculator.d_oreb = self.d_oreb_var.get()
            self.calculator.f_ud = self.f_ud_var.get()
            self.calculator.D_eqv = self.D_eqv_var.get()
            
            # Выполняем расчет
            df = self.calculator.run_calculation()
            
            # Очищаем графики
            self.ax1.clear()
            self.ax2.clear()
            self.ax3.clear()
            self.ax4.clear()
            
            # График 1: Температура приточного воздуха
            self.ax1.plot(df['t_x1'], df['t_x2'], 'b-', linewidth=2, label='Температура приточного воздуха')
            self.ax1.set_xlabel('Температура приточного воздуха (°C)')
            self.ax1.set_ylabel('Температура на выходе (°C)')
            self.ax1.set_title('Зависимость температуры приточного воздуха от входной температуры')
            self.ax1.grid(True, alpha=0.3)
            self.ax1.legend()
            
            # График 2: Эффективность теплообменника
            self.ax2.plot(df['t_x1'], df['effectiveness'], 'r-', linewidth=2, label='Эффективность')
            self.ax2.set_xlabel('Температура приточного воздуха (°C)')
            self.ax2.set_ylabel('Эффективность')
            self.ax2.set_title('Эффективность теплообменника')
            self.ax2.grid(True, alpha=0.3)
            self.ax2.legend()
            
            # График 3: Экономия энергии
            self.ax3.plot(df['t_x1'], df['energy_saving'], 'g-', linewidth=2, label='Экономия энергии (%)')
            self.ax3.set_xlabel('Температура приточного воздуха (°C)')
            self.ax3.set_ylabel('Экономия (%)')
            self.ax3.set_title('Экономия тепловой энергии')
            self.ax3.grid(True, alpha=0.3)
            self.ax3.legend()
            
            # График 4: Температура удаляемого воздуха
            self.ax4.plot(df['t_x1'], df['t_t2'], 'm-', linewidth=2, label='Температура удаляемого воздуха')
            self.ax4.set_xlabel('Температура приточного воздуха (°C)')
            self.ax4.set_ylabel('Температура удаляемого воздуха (°C)')
            self.ax4.set_title('Температура удаляемого воздуха на выходе')
            self.ax4.grid(True, alpha=0.3)
            self.ax4.legend()
            
            # Обновляем canvas
            self.canvas.draw()
            
            # Выводим информацию в консоль
            if len(df) > 0:
                print(f"Расчет завершен:")
                print(f"  - Расход воздуха: {self.calculator.G_v} м³/ч")
                print(f"  - Температура удаляемого воздуха: {self.calculator.t_t1} °C")
                print(f"  - Эффективность при -10°C: {df[df['t_x1'] == -10]['effectiveness'].iloc[0]:.3f}")
                print(f"  - Температура приточного воздуха при -10°C: {df[df['t_x1'] == -10]['t_x2'].iloc[0]:.2f} °C")
            else:
                print("Нет данных для отображения")
            
        except ValueError as e:
            messagebox.showerror("Ошибка ввода", f"Ошибка ввода данных: {str(e)}")
        except Exception as e:
            messagebox.showerror("Ошибка расчета", f"Ошибка при расчете: {str(e)}")
    
    def reset_parameters(self):
        """Сброс параметров к значениям по умолчанию"""
        self.G_v_var.set(self.calculator.G_v)
        self.t_t1_var.set(self.calculator.t_t1)
        self.x1_var.set(self.calculator.x1)
        self.F_var.set(self.calculator.F)
        self.f_fron_var.set(self.calculator.f_fron)
        self.l_var.set(self.calculator.l)
        self.d_oreb_var.set(self.calculator.d_oreb)
        self.f_ud_var.set(self.calculator.f_ud)
        self.D_eqv_var.set(self.calculator.D_eqv)
        
        self.update_calculation()

def signal_handler(sig, frame):
    print('Выход из программы...')
    sys.exit(0)

def main():
    """Основная функция"""
    # Обработка сигналов для корректного завершения
    signal.signal(signal.SIGINT, signal_handler)
    
    root = tk.Tk()
    app = HeatRecoveryGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()