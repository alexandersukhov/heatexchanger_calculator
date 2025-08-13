# calculator.py
"""
Модуль расчета утилизатора тепла
"""

import numpy as np
import pandas as pd

class HeatRecoveryCalculator:
    """Класс для расчета утилизатора тепла"""
    
    def __init__(self):
        # Параметры по умолчанию (из Excel)
        # 10 синих параметров
        self.G_v = 200  # Расход воздуха в м³/ч
        self.t_t1 = 20  # Начальная температура удаляемого воздуха (°C)
        self.x1 = 0.45  # Влажность удаляемого воздуха
        self.F = 16.32  # Площадь теплообменной поверхности (м²)
        self.f_fron = 0.04  # Площадь фронтального сечения (м²)
        self.l = 0.25  # Глубина фронтального сечения (м)
        self.d_oreb = 0.25  # Оребрение (мм)
        self.f_ud = 0.877  # Живое сечение по таблице (м²)
        self.D_eqv = 0.0022  # Эквивалентный диаметр (м)
        self.P_b = 101.83  # Барометрическое давление (кПа)
        
        # Константы
        self.R_air = 287.058  # Универсальная газовая постоянная для воздуха (Дж/(кг·К))
        self.C_p_air = 1005  # Удельная теплоемкость воздуха (Дж/(кг·К))
        self.lambda_air = 0.0259  # Теплопроводность воздуха при 18°C (Вт/(м·К))
        self.nu_air = 0.000015  # Кинематическая вязкость воздуха при 18°C (м²/с)
        self.Pr_air = 0.713  # Число Прандтля воздуха при 18°C
        
        # Таблица для расчета свойств воздуха (из Excel)
        self.table_data = {
            # начальная температура приточного воздуха
            't': [-35, -30, -25, -20, -15, -10, -5, 0, 5, 10, 15, 20, 25, 30],
            # плотность приточного воздуха
            'rho': [1.4840, 1.4530, 1.4224, 1.3943, 1.3673, 1.3413, 1.3163, 1.2920, 1.2690, 1.2470, 1.2260, 1.2060, 1.1870, 1.1690],
            # кинематическая вязкость приточного воздуха
            'nu': [0.000010, 0.000011, 0.000011, 0.00001, 0.000012, 0.000012, 0.000013, 0.000013, 0.000014, 0.000015, 0.000016, 0.000017, 0.000018, 0.000019],
            # число Прандтля
            'Pr': [0.7250, 0.7230, 0.7190, 0.7160, 0.7140, 0.7120, 0.7100, 0.7070, 0.7060, 0.7050, 0.7040, 0.7030, 0.7020, 0.7010],
            # Теплопроводность приточного воздуха
            'lambda': [0.0212, 0.0220, 0.0224, 0.0228, 0.0232, 0.0236, 0.0240, 0.0244, 0.0248, 0.0252, 0.0256, 0.0260, 0.0264, 0.0268]
        }
    
    def get_air_properties(self, t):
        """Получение термофизических свойств воздуха по температуре"""
        # Интерполяция значений
        t_table = np.array(self.table_data['t'])
        rho_table = np.array(self.table_data['rho'])
        nu_table = np.array(self.table_data['nu'])
        Pr_table = np.array(self.table_data['Pr'])
        lambda_table = np.array(self.table_data['lambda'])
        
        # Проверка границ диапазона
        if t < t_table[0]:
            t = t_table[0]
        elif t > t_table[-1]:
            t = t_table[-1]
        
        # Линейная интерполяция
        rho = np.interp(t, t_table, rho_table)
        nu = np.interp(t, t_table, nu_table)
        Pr = np.interp(t, t_table, Pr_table)
        lambda_air = np.interp(t, t_table, lambda_table)


        return [rho, nu, Pr, lambda_air]
    
    def calculate_reynolds(self, w, d_h, nu):
        """Расчет числа Рейнольдса"""
        # если w - ск-ть потока, d_h - диаметр, nu - кинематическая вязкость, то верно
        return w * d_h / nu
    
    def calculate_nusselt(self, Re, Pr):
        """Расчет числа Нуссельта (формула для плоских поверхностей)"""
        # Для турбулентного потока в каналах (в трубе)
        if Re > 10000:
            Nu = 0.023 * (Re ** 0.8) * (Pr ** 0.4)
        else:
            # Для ламинарного потока
            Nu = 3.66  # Для полностью развитого потока в круглом канале
        return Nu
    
    def calculate_heat_transfer_coefficient(self, Nu, lambda_air, D_eqv):
        """Расчет коэффициента теплообмена"""
        return Nu * lambda_air / D_eqv
    
    def calculate_ntu_w(self, K, F, G_v, C_min):
        """Расчет параметров NTU и W для моделирования теплообменника"""
        # NTU = K * F / C_min (Number of Heat Transfer Units
        NTU = K * F / C_min
        # W = C_min / C_max (для упрощения будем считать C_min = C_max)
        # минимальная расходная теплоемкость (водяной эквивалент) теплоносителей, Вт/К G*cp.
        W = 1.0
        return [NTU, W] # плохая практика (одна функция - одно значение)
    
    def calculate_effectiveness(self, NTU, W, mode='dry'):
        """Расчет эффективности теплообменника"""
        # Обработка граничных случаев для предотвращения деления на ноль
        if abs(W - 1.0) < 1e-10:  # Если W близко к 1
            # В этом случае эффективность стремится к 1
            return 1.0
        elif NTU < 1e-10:  # Если NTU очень маленькое
            # При малых NTU эффективность близка к 0
            return 0.0
        else:
            # Стандартная формула
            numerator = 1 - np.exp(-NTU * (1 - W))
            denominator = 1 - W * np.exp(-NTU * (1 - W))
            
            # Проверка на нулевой знаменатель
            if abs(denominator) < 1e-10:
                return 1.0 if numerator > 0 else 0.0
            
            effectiveness = numerator / denominator
            # Ограничение значения эффективности в допустимый диапазон
            return max(0.0, min(1.0, effectiveness))
    
    def calculate_temperature_out(self, t_x1, t_t1, effectiveness, mode='dry'):
        """Расчет температур на выходе"""
        delta_T = t_t1 - t_x1
        T_x2 = t_x1 + effectiveness * delta_T
        T_t2 = t_t1 - effectiveness * delta_T
        return T_x2, T_t2
    
    def calculate_energy_savings(self, t_x1, t_t1, effectiveness, mode='dry'):
        """Расчет экономии тепловой энергии"""
        # Предполагаем, что разница температур составляет 20°C (пример)
        # Мощность нагрева = G_v * C_p_air * (t_t1 - t_x1) / 3600 / 1000
        # Вместо точного расчета используем упрощенную модель
        return effectiveness * 100  # Процент экономии (для примера)
    
    def run_calculation(self, t_x1_list=None, mode='dry'):
        """Основной метод расчета с расширенными возможностями"""
        if t_x1_list is None:
            t_x1_list = np.arange(-35, 6, 1)
        
        results = []
        
        for t_x1 in t_x1_list:
            try:
                # Получаем свойства воздуха для приточного воздуха
                rho_x, nu_x, Pr_x, lambda_x = self.get_air_properties(t_x1)
                
                # Получаем свойства воздуха для удаляемого воздуха (предполагаем 20°C)
                rho_t, nu_t, Pr_t, lambda_t = self.get_air_properties(self.t_t1)
                
                # Скорость потока
                w = self.G_v / (3600 * rho_x * self.f_ud)
                
                # Числа Рейнольдса и Нуссельта
                Re_x = self.calculate_reynolds(w, self.D_eqv, nu_x)
                Nu_x = self.calculate_nusselt(Re_x, Pr_x)
                
                # Коэффициент теплообмена
                alpha_x = self.calculate_heat_transfer_coefficient(Nu_x, lambda_x, self.D_eqv)
                
                # Упрощенный расчет коэффициента теплопередачи
                # Используем среднее значение для упрощения
                K = (alpha_x + 39.0414) / 2  # Упрощенная модель
                
                # Расчет эффективности
                C_min = self.G_v * 1005 / 3600  # Минимальная теплоемкость (пример)
                NTU, W = self.calculate_ntu_w(K, self.F, self.G_v, C_min)
                effectiveness = self.calculate_effectiveness(NTU, W, mode)
                
                # Температуры на выходе
                T_x2, T_t2 = self.calculate_temperature_out(t_x1, self.t_t1, effectiveness, mode)
                
                # Энергия
                energy_saving = self.calculate_energy_savings(t_x1, self.t_t1, effectiveness, mode)
                
                results.append({
                    't_x1': t_x1,
                    't_x2': T_x2,
                    't_t2': T_t2,
                    'effectiveness': effectiveness,
                    'energy_saving': energy_saving,
                    'rho_x': rho_x,
                    'Re_x': Re_x,
                    'Nu_x': Nu_x,
                    'alpha_x': alpha_x
                })
            except Exception as e:
                print(f"Ошибка при расчете для t_x1={t_x1}: {str(e)}")
                continue
        
        return pd.DataFrame(results)
    
    def run_monthly_calculation(self, month_temps, mode='dry'):
        """Расчет для конкретных температур месяцев"""
        results = []
        for temp in month_temps:
            try:
                # Получаем свойства воздуха для приточного воздуха
                rho_x, nu_x, Pr_x, lambda_x = self.get_air_properties(temp)
                
                # Получаем свойства воздуха для удаляемого воздуха (предполагаем 20°C)
                rho_t, nu_t, Pr_t, lambda_t = self.get_air_properties(self.t_t1)
                
                # Скорость потока
                w = self.G_v / (3600 * rho_x * self.f_ud)
                
                # Числа Рейнольдса и Нуссельта
                Re_x = self.calculate_reynolds(w, self.D_eqv, nu_x)
                Nu_x = self.calculate_nusselt(Re_x, Pr_x)
                
                # Коэффициент теплообмена
                alpha_x = self.calculate_heat_transfer_coefficient(Nu_x, lambda_x, self.D_eqv)
                
                # Упрощенный расчет коэффициента теплопередачи
                K = (alpha_x + 39.0414) / 2  # Упрощенная модель
                
                # Расчет эффективности
                C_min = self.G_v * 1005 / 3600  # Минимальная теплоемкость (пример)
                NTU, W = self.calculate_ntu_w(K, self.F, self.G_v, C_min)
                effectiveness = self.calculate_effectiveness(NTU, W, mode)
                
                # Температуры на выходе
                T_x2, T_t2 = self.calculate_temperature_out(temp, self.t_t1, effectiveness, mode)
                
                # Энергия
                energy_saving = self.calculate_energy_savings(temp, self.t_t1, effectiveness, mode)
                
                results.append({
                    'temperature': temp,
                    't_x2': T_x2,
                    't_t2': T_t2,
                    'effectiveness': effectiveness,
                    'energy_saving': energy_saving
                })
            except Exception as e:
                print(f"Ошибка при расчете для температуры {temp}: {str(e)}")
                continue
        
        return pd.DataFrame(results)