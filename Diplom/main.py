import matplotlib

matplotlib.use('TkAgg')

import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import expon, gamma, weibull_min
import tkinter as tk
from tkinter import ttk, messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Цветовая палитра
COLORS = {
    'primary': '#4B5EA3',
    'secondary': '#7D8EC2',
    'accent': '#FF7E5D',
    'background': '#F5F7FA',
    'text': '#333333',
    'success': '#4CAF50',
    'warning': '#FFC107',
    'error': '#F44336'
}

# Современный стиль для matplotlib
plt.style.use('seaborn-v0_8')
plt.rcParams['axes.facecolor'] = '#FFFFFF'
plt.rcParams['figure.facecolor'] = '#FFFFFF'
plt.rcParams['axes.grid'] = True
plt.rcParams['grid.alpha'] = 0.3
plt.rcParams['axes.titleweight'] = 'bold'
plt.rcParams['axes.titlesize'] = 12


class ModernButton(ttk.Button):
    """Стилизованная кнопка с современным дизайном"""

    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self.style = ttk.Style()
        self.style.configure('Modern.TButton',
                             font=('Segoe UI', 10, 'bold'),
                             foreground='white',
                             background=COLORS['primary'],
                             borderwidth=0,
                             padding=8,
                             relief='flat')
        self.configure(style='Modern.TButton')


class ModernEntry(ttk.Entry):
    """Стилизованное поле ввода"""

    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self.style = ttk.Style()
        self.style.configure('Modern.TEntry',
                             font=('Segoe UI', 10),
                             bordercolor=COLORS['secondary'],
                             lightcolor=COLORS['secondary'],
                             fieldbackground='white',
                             padding=5,
                             relief='solid')
        self.configure(style='Modern.TEntry')


class ModernLabelFrame(ttk.LabelFrame):
    """Стилизованная рамка"""

    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self.style = ttk.Style()
        self.style.configure('Modern.TLabelframe',
                             font=('Segoe UI', 10, 'bold'),
                             foreground=COLORS['text'],
                             background=COLORS['background'],
                             bordercolor=COLORS['secondary'],
                             relief='solid')
        self.style.configure('Modern.TLabelframe.Label',
                             foreground=COLORS['primary'])
        self.configure(style='Modern.TLabelframe')


class DistributionConfigWindow(tk.Toplevel):
    def __init__(self, parent, current_distribution):
        super().__init__(parent)
        self.title("Настройка распределения доставки")
        self.geometry("400x350")
        self.resizable(False, False)
        self.configure(bg=COLORS['background'])

        try:
            self.iconbitmap('icon.ico')
        except:
            pass

        self.parent = parent
        self.result = None
        self.current_distribution = current_distribution.copy() if current_distribution else {
            'type': 'exponential',
            'lambda': 0.2
        }

        self.dist_var = tk.StringVar(value=self.current_distribution['type'])

        self.create_widgets()
        self.protocol("WM_DELETE_WINDOW", self.cancel)

    def create_widgets(self):
        main_frame = ttk.Frame(self, style='Modern.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        header = ttk.Label(main_frame,
                           text="Настройка распределения доставки",
                           font=('Segoe UI', 12, 'bold'),
                           foreground=COLORS['primary'])
        header.pack(pady=(0, 15))

        # Выбор типа распределения
        dist_frame = ModernLabelFrame(main_frame, text="Тип распределения")
        dist_frame.pack(fill=tk.X, pady=5, padx=5)

        ttk.Radiobutton(dist_frame, text="Экспоненциальное",
                        variable=self.dist_var, value="exponential",
                        command=self.update_parameters).pack(anchor=tk.W, padx=5, pady=2)
        ttk.Radiobutton(dist_frame, text="Гамма",
                        variable=self.dist_var, value="gamma",
                        command=self.update_parameters).pack(anchor=tk.W, padx=5, pady=2)
        ttk.Radiobutton(dist_frame, text="Вейбула",
                        variable=self.dist_var, value="weibull",
                        command=self.update_parameters).pack(anchor=tk.W, padx=5, pady=2)

        # Параметры распределения
        self.params_frame = ModernLabelFrame(main_frame, text="Параметры распределения")
        self.params_frame.pack(fill=tk.X, pady=5, padx=5)

        self.create_parameter_fields()

        # Кнопки
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0), padx=5)

        ModernButton(button_frame,
                     text="Отмена",
                     command=self.cancel).pack(side=tk.RIGHT, padx=5)
        ModernButton(button_frame,
                     text="Сохранить",
                     command=self.save).pack(side=tk.RIGHT, padx=5)

    def create_parameter_fields(self):
        for widget in self.params_frame.winfo_children():
            widget.destroy()

        dist_type = self.dist_var.get()

        if dist_type == "exponential":
            self.create_exponential_params(self.current_distribution if self.current_distribution.get("type") == "exponential" else {})
        elif dist_type == "gamma":
            self.create_gamma_params(self.current_distribution if self.current_distribution.get("type") == "gamma" else {})
        elif dist_type == "weibull":
            self.create_weibull_params(self.current_distribution if self.current_distribution.get("type") == "weibull" else {})

    def create_exponential_params(self, params):
        frame = ttk.Frame(self.params_frame)
        frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(frame, text="λ:", font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=(0, 10))

        self.lambda_entry = ModernEntry(frame, width=10)
        self.lambda_entry.insert(0, str(params.get('lambda', 0.2)))
        self.lambda_entry.pack(side=tk.RIGHT)

    def create_gamma_params(self, params):
        frame1 = ttk.Frame(self.params_frame)
        frame1.pack(fill=tk.X, padx=5, pady=5)
        frame2 = ttk.Frame(self.params_frame)
        frame2.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(frame1, text="k:", font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=(0, 10))
        self.k_entry = ModernEntry(frame1, width=10)
        self.k_entry.insert(0, str(params.get('k', 2.0)))
        self.k_entry.pack(side=tk.RIGHT)

        ttk.Label(frame2, text="θ:", font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=(0, 10))
        self.theta_entry = ModernEntry(frame2, width=10)
        self.theta_entry.insert(0, str(params.get('theta', 0.1)))
        self.theta_entry.pack(side=tk.RIGHT)

    def create_weibull_params(self, params):
        frame1 = ttk.Frame(self.params_frame)
        frame1.pack(fill=tk.X, padx=5, pady=5)
        frame2 = ttk.Frame(self.params_frame)
        frame2.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(frame1, text="k:", font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=(0, 10))
        self.c_entry = ModernEntry(frame1, width=10)
        self.c_entry.insert(0, str(params.get('c', 1.5)))
        self.c_entry.pack(side=tk.RIGHT)

        ttk.Label(frame2, text="λ:", font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=(0, 10))
        self.weibull_lambda_entry = ModernEntry(frame2, width=10)
        self.weibull_lambda_entry.insert(0, str(params.get('lambda', 0.2)))
        self.weibull_lambda_entry.pack(side=tk.RIGHT)

    def update_parameters(self):
        self.create_parameter_fields()

    def validate_params(self):
        dist_type = self.dist_var.get()

        try:
            if dist_type == "exponential":
                lambda_val = float(self.lambda_entry.get())
                if lambda_val <= 0:
                    raise ValueError("λ должен быть положительным числом")
                return {'type': 'exponential', 'lambda': lambda_val}

            elif dist_type == "gamma":
                k = float(self.k_entry.get())
                theta = float(self.theta_entry.get())
                if k <= 0 or theta <= 0:
                    raise ValueError("Параметры должны быть положительными числами")
                return {'type': 'gamma', 'k': k, 'theta': theta}

            elif dist_type == "weibull":
                c = float(self.c_entry.get())
                lambda_val = float(self.weibull_lambda_entry.get())
                if c <= 0 or lambda_val <= 0:
                    raise ValueError("Параметры должны быть положительными числами")
                return {'type': 'weibull', 'c': c, 'lambda': lambda_val}

        except ValueError as e:
            messagebox.showerror("Ошибка", f"Некорректные параметры: {e}")
            return None

    def save(self):
        params = self.validate_params()
        if params:
            self.result = params
            self.destroy()

    def cancel(self):
        self.result = None
        self.destroy()



class DemandConfigWindow(tk.Toplevel):
    def __init__(self, parent, current_values=None):
        super().__init__(parent)
        self.title("Конфигурация функции спроса")
        self.geometry("420x400")
        self.resizable(False, False)
        self.configure(bg=COLORS['background'])

        try:
            self.iconbitmap('icon.ico')
        except:
            pass

        self.parent = parent
        self.result = None

        self.default_values = {
            'sigma1_coef': 0.25,
            'sigma2_coef': 0.25,
            'sigma3_coef': 0.25
        }

        self.current_values = current_values if current_values else self.default_values.copy()

        self.create_widgets()
        self.protocol("WM_DELETE_WINDOW", self.cancel)

    def create_widgets(self):
        main_frame = ttk.Frame(self, style='Modern.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        header = ttk.Label(main_frame,
                           text="Настройки волатильности спроса",
                           font=('Segoe UI', 12, 'bold'),
                           foreground=COLORS['primary'])
        header.pack(pady=(0, 15))

        input_frame = ModernLabelFrame(main_frame, text="Коэффициенты σ (0–0.5)")
        input_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.create_input_field(input_frame, "Ресурс 1:", 'sigma1_coef', 0)
        self.create_input_field(input_frame, "Ресурс 2:", 'sigma2_coef', 1)
        self.create_input_field(input_frame, "Ресурс 3:", 'sigma3_coef', 2)

        info_text = (
            "Коэффициенты σ определяют волатильность спроса.\n"
            "Допустимый диапазон значений: от 0 (стабильный) до 0.5 (высокая волатильность).\n"
            "Более высокие значения могут привести к раннему исчерпанию ресурсов."
        )
        info_label = ttk.Label(main_frame,
                               text=info_text,
                               font=('Segoe UI', 9),
                               foreground=COLORS['text'],
                               wraplength=350,
                               justify=tk.LEFT)
        info_label.pack(pady=10)

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(5, 0))

        ModernButton(button_frame,
                     text="По умолчанию",
                     command=self.set_defaults).pack(side=tk.LEFT, padx=5)
        ModernButton(button_frame,
                     text="Отмена",
                     command=self.cancel).pack(side=tk.RIGHT, padx=5)
        ModernButton(button_frame,
                     text="Сохранить",
                     command=self.save).pack(side=tk.RIGHT, padx=5)

    def create_input_field(self, parent, label, param, row):
        frame = ttk.Frame(parent)
        frame.grid(row=row, column=0, sticky='ew', padx=5, pady=5)

        ttk.Label(frame,
                  text=label,
                  font=('Segoe UI', 10),
                  foreground=COLORS['text']).pack(side=tk.LEFT, padx=(0, 10))

        entry = ModernEntry(frame, width=10, validate="key")
        entry['validatecommand'] = (self.register(self.validate_coef), '%P')
        entry.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        entry.insert(0, str(self.current_values[param]))

        setattr(self, f'{param}_entry', entry)

    def validate_coef(self, value):
        """Проверка, что введено число от 0 до 0.5"""
        if value == "":
            return True
        try:
            num = float(value)
            return 0 <= num <= 0.5
        except ValueError:
            return False

    def set_defaults(self):
        self.sigma1_coef_entry.delete(0, tk.END)
        self.sigma1_coef_entry.insert(0, str(self.default_values['sigma1_coef']))
        self.sigma2_coef_entry.delete(0, tk.END)
        self.sigma2_coef_entry.insert(0, str(self.default_values['sigma2_coef']))
        self.sigma3_coef_entry.delete(0, tk.END)
        self.sigma3_coef_entry.insert(0, str(self.default_values['sigma3_coef']))

    def save(self):
        try:
            sigma1 = float(self.sigma1_coef_entry.get() or 0)
            sigma2 = float(self.sigma2_coef_entry.get() or 0)
            sigma3 = float(self.sigma3_coef_entry.get() or 0)

            if not (0 <= sigma1 <= 0.5) or not (0 <= sigma2 <= 0.5) or not (0 <= sigma3 <= 0.5):
                raise ValueError("Коэффициенты должны быть в диапазоне от 0 до 0.5")

            self.result = {
                'sigma1_coef': sigma1,
                'sigma2_coef': sigma2,
                'sigma3_coef': sigma3
            }
            self.destroy()
        except ValueError as e:
            messagebox.showerror("Ошибка", f"Некорректные данные:\n{e}")

    def cancel(self):
        self.result = None
        self.destroy()


class ResultsWindow(tk.Toplevel):
    def __init__(self, parent, figures, results):
        super().__init__(parent)
        self.title("Результаты моделирования")
        self.state("zoomed")  # Открываем сразу на весь экран
        self.configure(bg=COLORS['background'])

        try:
            self.iconbitmap('icon.ico')
        except:
            pass

        self.figures = figures
        self.results = results
        self.current_graph = 0

        self.create_widgets()
        self.show_current_graph()

        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def on_close(self):
        for fig in self.figures:
            plt.close(fig)
        self.destroy()

    def create_widgets(self):
        main_frame = ttk.Frame(self, style='Modern.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        header = ttk.Label(main_frame,
                           text="Результаты моделирования запасов",
                           font=('Segoe UI', 14, 'bold'),
                           foreground=COLORS['primary'])
        header.pack(pady=(0, 15))

        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Графики
        graph_frame = ModernLabelFrame(content_frame, text="Визуализация данных")
        graph_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        self.graph_canvas = None
        self.graph_area = ttk.Frame(graph_frame)
        self.graph_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        nav_frame = ttk.Frame(graph_frame)
        nav_frame.pack(fill=tk.X, pady=10, padx=10)

        self.prev_button = ModernButton(nav_frame,
                                        text="← Назад",
                                        command=self.show_prev_graph,
                                        style='Secondary.TButton')
        self.prev_button.pack(side=tk.LEFT, padx=5)

        self.graph_label = ttk.Label(nav_frame,
                                     text="",
                                     font=('Segoe UI', 10),
                                     foreground=COLORS['text'])
        self.graph_label.pack(side=tk.LEFT, expand=True)

        self.next_button = ModernButton(nav_frame,
                                        text="Вперед →",
                                        command=self.show_next_graph,
                                        style='Secondary.TButton')
        self.next_button.pack(side=tk.RIGHT, padx=5)

        # Панель с инфой
        info_frame = ModernLabelFrame(content_frame, text="Ключевые показатели", width=300)
        info_frame.pack(side=tk.RIGHT, fill=tk.Y)
        info_frame.pack_propagate(False)

        info_text = tk.Text(info_frame,
                            wrap=tk.WORD,
                            font=('Segoe UI', 10),
                            bg='white',
                            fg=COLORS['text'],
                            padx=10,
                            pady=10,
                            relief='flat')
        info_text.pack(fill=tk.BOTH, expand=True)

        # В методе create_widgets класса ResultsWindow, в блоке info_text:
        info_text.insert(tk.END, "📊 Распределение доставки\n\n", 'header')
        dist_params = self.results.get('distribution_params', {})
        if dist_params.get('type') == 'exponential':
            info_text.insert(tk.END, f"• Тип: Экспоненциальное\n• λ: {dist_params.get('lambda', 0):.2f}\n\n")
        elif dist_params.get('type') == 'gamma':
            info_text.insert(tk.END,
                             f"• Тип: Гамма\n• k: {dist_params.get('k', 0):.2f}\n• θ: {dist_params.get('theta', 0):.2f}\n\n")
        elif dist_params.get('type') == 'weibull':
            info_text.insert(tk.END,
                             f"• Тип: Вейбула\n• k: {dist_params.get('c', 0):.2f}\n• λ: {dist_params.get('lambda', 0):.2f}\n\n")
        info_text.insert(tk.END, "📊 Результаты моделирования\n\n", 'header')
        info_text.insert(tk.END, f"• Начальная закупка: {self.results['Ym'] / 1e6:.2f} млн руб\n")
        info_text.insert(tk.END, f"• Полная закупка без модели: {self.results['Yz'] / 1e6:.2f} млн руб\n")
        info_text.insert(tk.END, f"• Экономия: {self.results['savings']:.1f}%\n\n")

        info_text.insert(tk.END, "📦 Объёмы начальных закупок\n\n", 'header')
        info_text.insert(tk.END, f"• Ресурс 1: 100.0%\n")
        info_text.insert(tk.END, f"• Ресурс 2: {self.results['k2'] * 100:.1f}%\n")
        info_text.insert(tk.END, f"• Ресурс 3: {self.results['k3'] * 100:.1f}%\n\n")

        info_text.insert(tk.END, "⏱ Параметры заказов\n\n", 'header')
        info_text.insert(tk.END,
                         f"• Ресурс 2: заказ в {self.results['order_time2']:.1f} дн., доставка за {self.results['delivery_time2']:.1f} дн. (время пополнения: {self.results['t2']:.1f} дн.)\n")
        info_text.insert(tk.END,
                         f"• Ресурс 3: заказ в {self.results['order_time3']:.1f} дн., доставка за {self.results['delivery_time3']:.1f} дн. (время пополнения: {self.results['t3']:.1f} дн.)\n\n")

        info_text.tag_configure('header', font=('Segoe UI', 10, 'bold'), foreground=COLORS['primary'])
        info_text.configure(state=tk.DISABLED)

    def show_current_graph(self):
        if self.graph_canvas:
            self.graph_canvas.get_tk_widget().destroy()

        self.graph_canvas = FigureCanvasTkAgg(self.figures[self.current_graph], master=self.graph_area)
        self.graph_canvas.draw()
        self.graph_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        self.graph_label.config(text=f"График {self.current_graph + 1} из {len(self.figures)}")

        self.prev_button.config(state=tk.NORMAL if self.current_graph > 0 else tk.DISABLED)
        self.next_button.config(state=tk.NORMAL if self.current_graph < len(self.figures) - 1 else tk.DISABLED)

    def show_next_graph(self):
        if self.current_graph < len(self.figures) - 1:
            self.current_graph += 1
            self.show_current_graph()

    def show_prev_graph(self):
        if self.current_graph > 0:
            self.current_graph -= 1
            self.show_current_graph()


class Application(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Модель управления запасами")
        self.geometry("600x600")
        self.resizable(False, False)  # Запретить изменение размера окна
        self.configure(bg=COLORS['background'])

        try:
            self.iconbitmap('icon.ico')
        except:
            pass

        self.setup_styles()

        self.demand_params = {
            'sigma1_coef': 0.25,
            'sigma2_coef': 0.25,
            'sigma3_coef': 0.25
        }
        self.distribution_params = {
            'type': 'exponential',
            'lambda': 0.2
        }

        self.create_widgets()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def setup_styles(self):
        style = ttk.Style()

        # Общий стиль
        style.theme_use('clam')
        style.configure('.',
                        font=('Segoe UI', 10),
                        background=COLORS['background'])

        # Стиль для рамок
        style.configure('Modern.TFrame',
                        background=COLORS['background'],
                        borderwidth=0)

        # Стиль для кнопок
        style.configure('Modern.TButton',
                        font=('Segoe UI', 10, 'bold'),
                        foreground='white',
                        background=COLORS['primary'],
                        borderwidth=0,
                        padding=8,
                        relief='flat')
        style.map('Modern.TButton',
                  background=[('active', COLORS['secondary']), ('disabled', '#CCCCCC')])

        style.configure('Secondary.TButton',
                        font=('Segoe UI', 10),
                        foreground='white',
                        background=COLORS['secondary'],
                        borderwidth=0,
                        padding=6,
                        relief='flat')

        # Стиль для полей ввода
        style.configure('Modern.TEntry',
                        font=('Segoe UI', 10),
                        foreground=COLORS['text'],
                        fieldbackground='white',
                        bordercolor=COLORS['secondary'],
                        lightcolor=COLORS['secondary'],
                        padding=5,
                        relief='solid')

        # Стиль для LabelFrame
        style.configure('Modern.TLabelframe',
                        font=('Segoe UI', 10, 'bold'),
                        foreground=COLORS['primary'],
                        background=COLORS['background'],
                        bordercolor=COLORS['secondary'],
                        relief='solid')
        style.configure('Modern.TLabelframe.Label',
                        foreground=COLORS['primary'])

    def on_close(self):
        self.destroy()

    def validate_input(self, value, field_name):
        if value == "":
            return True
        try:
            num = float(value)
            if num <= 0:
                messagebox.showerror("Ошибка", f"{field_name} должно быть положительным числом")
                return False
            return True
        except ValueError:
            messagebox.showerror("Ошибка", f"{field_name} должно быть числом")
            return False

    def validate_all_inputs(self):
        fields = [
            ("Объём закупки ресурса 1", self.entries["entry_q1"].get()),
            ("Объём закупки ресурса 2", self.entries["entry_q2"].get()),
            ("Объём закупки ресурса 3", self.entries["entry_q3"].get()),
            ("Затраты на ресурс 1", self.entries["entry_d1"].get()),
            ("Затраты на ресурс 2", self.entries["entry_d2"].get()),
            ("Затраты на ресурс 3", self.entries["entry_d3"].get()),
            ("Период моделирования", self.entries["entry_T"].get()),
        ]

        for name, value in fields:
            if not self.validate_input(value, name):
                return False
        return True

    def create_widgets(self):
        # Главный контейнер
        main_frame = ttk.Frame(self, style='Modern.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Заголовок
        header = ttk.Label(main_frame,
                           text="Модель управления запасами",
                           font=('Segoe UI', 16, 'bold'),
                           foreground=COLORS['primary'],
                           background=COLORS['background'])
        header.pack(pady=(0, 20))

        # Фрейм с параметрами
        input_frame = ModernLabelFrame(main_frame, text="Параметры модели")
        input_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        input_frame.columnconfigure(0, weight=1)  # Центрируем

        # Поля для ввода
        fields = [
            ("Объём закупки ресурса 1 (q1)", "entry_q1"),
            ("Объём закупки ресурса 2 (q2)", "entry_q2"),
            ("Объём закупки ресурса 3 (q3)", "entry_q3"),
            ("Затраты на ресурс 1 (d1)", "entry_d1"),
            ("Затраты на ресурс 2 (d2)", "entry_d2"),
            ("Затраты на ресурс 3 (d3)", "entry_d3"),
            ("Период моделирования, дней (T)", "entry_T"),
        ]

        self.entries = {}

        for i, (label_text, var_name) in enumerate(fields):
            row_frame = ttk.Frame(input_frame)
            row_frame.grid(row=i, column=0, sticky='ew', padx=10, pady=5)

            ttk.Label(row_frame,
                      text=label_text,
                      font=('Segoe UI', 10),
                      foreground=COLORS['text'],
                      background=COLORS['background']).pack(side=tk.LEFT, padx=(0, 10))

            entry = ModernEntry(row_frame, width=15)
            entry.pack(side=tk.RIGHT, fill=tk.X, expand=True)
            self.entries[var_name] = entry

        # Кнопка конфигурации спроса
        config_button = ModernButton(input_frame,
                                     text="Настроить волатильность спроса",
                                     command=self.configure_demand,
                                     style='Secondary.TButton')
        config_button.grid(row=len(fields), column=0, pady=5, padx=10, sticky='ew')

        # Кнопка конфигурации распределения
        dist_button = ModernButton(input_frame,
                                   text="Настроить распределение доставки",
                                   command=self.configure_distribution,
                                   style='Secondary.TButton')
        dist_button.grid(row=len(fields) + 1, column=0, pady=5, padx=10, sticky='ew')

        # Кнопка запуска моделирования
        run_button = ModernButton(main_frame,
                                  text="Запустить моделирование",
                                  command=self.start_simulation)
        run_button.pack(pady=20, ipadx=20)
        self.set_default_values()

    def set_default_values(self):
        self.entries["entry_q1"].insert(0, "17900")
        self.entries["entry_q2"].insert(0, "58000")
        self.entries["entry_q3"].insert(0, "201915")
        self.entries["entry_d1"].insert(0, "660.73")
        self.entries["entry_d2"].insert(0, "176.45")
        self.entries["entry_d3"].insert(0, "37.17")
        self.entries["entry_T"].insert(0, "30")

    def configure_demand(self):
        config_window = DemandConfigWindow(self, self.demand_params)
        self.wait_window(config_window)

        if config_window.result:
            self.demand_params = config_window.result

    def configure_distribution(self):
        config_window = DistributionConfigWindow(self, self.distribution_params)
        self.wait_window(config_window)

        if config_window.result:
            self.distribution_params = config_window.result

    def start_simulation(self):
        if not self.validate_all_inputs():
            return

        try:
            q1 = float(self.entries["entry_q1"].get())
            q2 = float(self.entries["entry_q2"].get())
            q3 = float(self.entries["entry_q3"].get())
            d1 = float(self.entries["entry_d1"].get())
            d2 = float(self.entries["entry_d2"].get())
            d3 = float(self.entries["entry_d3"].get())
            T = float(self.entries["entry_T"].get())

            mu1, mu2, mu3 = q1 / T, q2 / T, q3 / T
            sigma1 = self.demand_params['sigma1_coef'] * mu1
            sigma2 = self.demand_params['sigma2_coef'] * mu2
            sigma3 = self.demand_params['sigma3_coef'] * mu3

            model = ThreeProductInventoryModel(q1, q2, q3,
                                               d1, d2, d3,
                                               mu1, mu2, mu3,
                                               sigma1, sigma2, sigma3,
                                               T, self.distribution_params)
            results = model.run_simulation()

            ResultsWindow(self, results['figures'], results)

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при моделировании:\n{e}")


class ThreeProductInventoryModel:
    def __init__(self, q1, q2, q3, d1, d2, d3, mu1, mu2, mu3, sigma1, sigma2, sigma3, T, distribution_params):
        self.q1, self.q2, self.q3 = q1, q2, q3
        self.d1, self.d2, self.d3 = d1, d2, d3
        self.mu1, self.mu2, self.mu3 = mu1, mu2, mu3
        self.sigma1, self.sigma2, self.sigma3 = sigma1, sigma2, sigma3
        self.T = T
        self.distribution_params = distribution_params
        self.Y = 0
        self.a1 = d1 * q1
        self.a2 = d2 * q2
        self.a3 = d3 * q3

        self.b1 = d1 * mu1
        self.b2 = d2 * mu2
        self.b3 = d3 * mu3
        self.b = self.b1 + self.b2 + self.b3

        self.c1 = d1 * sigma1
        self.c2 = d2 * sigma2
        self.c3 = d3 * sigma3
        self.c = self.c1 + self.c2 + self.c3

        self.Yz = self.a1 + self.a2 + self.a3

    def calculate_k3_t3(self):
        denominator = (self.b + self.b3)
        t3 = (self.a3 / denominator) + ((self.c + self.c3) ** 2) / (2 * denominator ** 2)
        k3 = (self.b3 / denominator) + ((self.c + self.c3) * (self.b3 * self.c - self.b * self.c3)) / (
                2 * self.a3 * denominator ** 2)
        return k3, t3

    def calculate_k2_t2(self, k3):
        numerator = self.a2 + self.a3 * (1 - k3)
        denominator = self.b + self.b2
        t2 = (numerator / denominator) + ((self.c + self.c2) ** 2) / (2 * denominator ** 2)
        k2 = (numerator / (self.a2 * denominator)) * self.b2 + \
             ((self.c + self.c2) * (self.b2 * self.c - self.b * self.c2)) / (2 * self.a2 * denominator ** 2)
        return k2, t2

    def sample_delivery_time(self, max_time):
        dist_type = self.distribution_params['type']

        if dist_type == 'exponential':
            lambda_val = self.distribution_params['lambda']
            return min(expon.rvs(scale=1 / lambda_val), max_time)
        elif dist_type == 'gamma':
            k = self.distribution_params['k']
            theta = self.distribution_params['theta']
            return min(gamma.rvs(k, scale=theta), max_time)
        elif dist_type == 'weibull':
            c = self.distribution_params['c']
            lambda_val = self.distribution_params['lambda']
            return min(weibull_min.rvs(c, scale=lambda_val), max_time)
        else:
            return min(expon.rvs(scale=1 / 0.2), max_time)

    def simulate_inventory(self, k2, k3, t2, t3, n_steps=10000):
        time_points = np.linspace(0, self.T, n_steps)
        inventory1 = np.zeros_like(time_points)
        inventory2 = np.zeros_like(time_points)
        inventory3 = np.zeros_like(time_points)
        total_cost = np.zeros_like(time_points)

        delivery_time3 = self.sample_delivery_time(t3)
        delivery_time2 = self.sample_delivery_time(t2)

        order_time3 = max(0, t3 - delivery_time3)
        order_time2 = max(0, t2 - delivery_time2)

        inventory1[0] = self.q1
        inventory2[0] = k2 * self.q2
        inventory3[0] = k3 * self.q3
        total_cost[0] = self.a1 + self.a2 * k2 + self.a3 * k3
        self.Y = total_cost[0]

        order_placed3 = False
        order_placed2 = False
        delivered3 = False
        delivered2 = False

        for i in range(1, len(time_points)):
            t = time_points[i]
            dt = t - time_points[i - 1]

            epsilon = np.random.normal(0, 1)
            dx1 = max(self.mu1 * dt + self.sigma1 * np.sqrt(dt) * epsilon, 0)
            dx2 = max(self.mu2 * dt + self.sigma2 * np.sqrt(dt) * epsilon, 0)
            dx3 = max(self.mu3 * dt + self.sigma3 * np.sqrt(dt) * epsilon, 0)

            inventory1[i] = max(inventory1[i - 1] - dx1, 0)
            inventory2[i] = max(inventory2[i - 1] - dx2, 0)
            inventory3[i] = max(inventory3[i - 1] - dx3, 0)

            if not order_placed3 and t >= order_time3:
                order_placed3 = True

            if order_placed3 and not delivered3 and t >= t3:
                inventory3[i] += (1 - k3) * self.q3
                total_cost[i] += (1 - k3) * self.a3
                delivered3 = True

            if not order_placed2 and t >= order_time2:
                order_placed2 = True

            if order_placed2 and not delivered2 and t >= t2:
                inventory2[i] += (1 - k2) * self.q2
                total_cost[i] += (1 - k2) * self.a2
                delivered2 = True

            total_cost[i] += total_cost[i - 1]

        return time_points, inventory1, inventory2, inventory3, total_cost, order_time2, order_time3, delivery_time2, delivery_time3

    def create_inventory_plot(self, time_points, inv1, inv2, inv3, t2, t3, order_time2, order_time3):
        plt.style.use('seaborn-v0_8-muted')
        fig, ax = plt.subplots(figsize=(10, 5.625))  # 16:9 соотношение

        ax.plot(time_points, inv1, label='Ресурс 1', linewidth=3, color='#4C72B0')
        ax.plot(time_points, inv2, label='Ресурс 2', linewidth=3, color='#DD8452')
        ax.plot(time_points, inv3, label='Ресурс 3', linewidth=3, color='#55A868')

        ax.axvline(order_time2, color='#DD8452', linestyle=':', linewidth=2)
        ax.axvline(t2, color='#DD8452', linestyle='--', linewidth=2)
        ax.axvline(order_time3, color='#55A868', linestyle=':', linewidth=2)
        ax.axvline(t3, color='#55A868', linestyle='--', linewidth=2)

        y_max = max(inv1.max(), inv2.max(), inv3.max())
        y_min = min(inv1.min(), inv2.min(), inv3.min())
        spacing = (y_max - y_min) * 0.08
        y_center = y_min + (y_max - y_min) / 2

        ax.annotate('', xy=(order_time2, y_center + spacing), xytext=(t2, y_center + spacing),
                    arrowprops=dict(arrowstyle='<->', lw=2, color='#DD8452'))
        ax.text((order_time2 + t2) / 2, y_center + spacing * 1.5,
                f'Доставка ресурса 2: {t2 - order_time2:.1f} дн.',
                ha='center', fontsize=10, color='#DD8452',
                bbox=dict(facecolor='white', edgecolor='#DD8452'))

        ax.annotate('', xy=(order_time3, y_center - spacing), xytext=(t3, y_center - spacing),
                    arrowprops=dict(arrowstyle='<->', lw=2, color='#55A868'))
        ax.text((order_time3 + t3) / 2, y_center - spacing * 1.9,
                f'Доставка ресурса 3: {t3 - order_time3:.1f} дн.',
                ha='center', fontsize=10, color='#55A868',
                bbox=dict(facecolor='white', edgecolor='#55A868'))

        ax.set_title('Динамика запасов ресурсов', fontsize=14, fontweight='bold')
        ax.set_xlabel('Время (дни)', fontsize=11)
        ax.set_ylabel('Остаток на складе (кг)', fontsize=11)
        ax.legend(fontsize=10, loc='upper right')
        ax.grid(True, linestyle='--', alpha=0.4)
        plt.tight_layout()

        return fig

    def create_costs_plot(self, time_points, total_cost):
        plt.style.use('seaborn-v0_8-muted')
        fig, ax = plt.subplots(figsize=(10, 5.625))

        ax.plot(time_points, total_cost, color='#4C72B0', linewidth=3, label='Совокупные затраты')
        ax.axhline(y=self.Y, color='red', linestyle='--', linewidth=2,
                   label='Начальная закупка')
        ax.axhline(y=total_cost[-1], color='#55A868', linestyle='--', linewidth=2,
                   label='Финальные затраты')

        ax.set_title('Совокупные затраты с течением времени', fontsize=14, fontweight='bold')
        ax.set_xlabel('Время (дни)', fontsize=11)
        ax.set_ylabel('Затраты (руб)', fontsize=11)

        # Упрощенная легенда без числовых значений
        ax.legend(fontsize=10, loc='center right', bbox_to_anchor=(1, 0.5))

        ax.grid(True, linestyle='--', alpha=0.4)
        plt.tight_layout()
        return fig

    def create_comparison_plot(self, k2, k3):
        plt.style.use('seaborn-v0_8-muted')
        fig, ax = plt.subplots(figsize=(10, 5.625))  # 16:9 соотношение

        products = ['Ресурс 1', 'Ресурс 2', 'Ресурс 3']
        base = [self.q1, self.q2, self.q3]
        optimized = [self.q1, k2 * self.q2, k3 * self.q3]

        x = np.arange(len(products))
        width = 0.35

        bars1 = ax.bar(x - width / 2, base, width, label='Без модели', color='#C44E52')
        bars2 = ax.bar(x + width / 2, optimized, width, label='С моделью', color='#55A868')

        ax.set_xticks(x)
        ax.set_xticklabels(products, fontsize=10)
        ax.set_ylabel('Объём закупки (кг)', fontsize=10)
        ax.set_title('Сравнение закупок с моделью и без', fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)

        for bar in bars1 + bars2:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, height + max(base) * 0.01,
                    f'{height / 1000:.1f}K', ha='center', fontsize=9)

        ax.grid(axis='y', linestyle='--', alpha=0.3)
        plt.tight_layout()

        return fig

    def run_simulation(self):
        k3, t3 = self.calculate_k3_t3()
        k2, t2 = self.calculate_k2_t2(k3)
        results = self.simulate_inventory(k2, k3, t2, t3, int(self.T * 5))

        # Создаем фигуры для графиков
        fig1 = self.create_inventory_plot(results[0], results[1], results[2], results[3], t2, t3, results[5],
                                          results[6])
        fig2 = self.create_costs_plot(results[0], results[4])
        fig3 = self.create_comparison_plot(k2, k3)

        return {
            'figures': [fig1, fig2, fig3],
            'k2': k2,
            'k3': k3,
            't2': t2,
            't3': t3,
            'order_time2': results[5],
            'order_time3': results[6],
            'delivery_time2': results[7],
            'delivery_time3': results[8],
            'Ym': self.a1 + self.a2 * k2 + self.a3 * k3,
            'Yz': self.Yz,
            'savings': (self.Yz - (self.a1 + self.a2 * k2 + self.a3 * k3)) / self.Yz * 100,
            'a1': self.a1,
            'a2': self.a2,
            'a3': self.a3,
            'distribution_params': self.distribution_params
        }


if __name__ == "__main__":
    app = Application()
    app.mainloop()