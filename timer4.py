import tkinter as tk
from tkinter import ttk
import time
import threading
import sys
import os
import json

class SimpleTimer:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Таймер")
        
        # Настройка окна как полоски (высота как у трея)
        self.root.geometry("390x32")  # Увеличена ширина для крестика
        self.root.resizable(False, False)
        
        # Убираем стандартные границы окна для более компактного вида
        self.root.overrideredirect(True)  # Убираем заголовок окна
        
        # Настройка окна "поверх всех"
        self.root.attributes('-topmost', True)
        
        # Файл для сохранения состояния
        self.save_file = "timer_state.json"
        
        # Переменные
        self.running = False
        self.current_time = self.load_time()  # Загружаем сохранённое время
        
        # Настройка стилей
        self.root.configure(bg='#1e1e1e')
        
        # Создаём контекстное меню для выхода
        self.create_context_menu()
        
        # Главный контейнер (без отступов)
        main_frame = tk.Frame(self.root, bg='#1e1e1e', height=32)
        main_frame.pack(expand=True, fill='both')
        main_frame.pack_propagate(False)  # Фиксируем высоту
        
        # Стиль для кнопок
        button_style = {
            'font': ("Segoe UI", 9),
            'borderwidth': 0,
            'cursor': 'hand2',
            'relief': 'flat',
            'padx': 8,
            'pady': 0,
            'height': 1
        }
        
        # Кнопка Очистить (первая)
        self.clear_btn = tk.Button(
            main_frame,
            text="🗑",
            bg='#f44336',
            fg='white',
            command=self.clear_timer,
            **button_style
        )
        self.clear_btn.pack(side=tk.LEFT, padx=(5, 2), pady=4)
        
        # Таймер (с меньшим шрифтом)
        self.time_label = tk.Label(
            main_frame,
            text=self.format_time(self.current_time),
            font=("Segoe UI", 16, "bold"),  # Уменьшен размер шрифта
            bg='#1e1e1e',
            fg='#4caf50',
            width=10  # Фиксированная ширина для стабильности
        )
        self.time_label.pack(side=tk.LEFT, padx=(5, 5), pady=4)
        
        # Кнопка Старт
        self.play_btn = tk.Button(
            main_frame,
            text="▶",
            bg='#4caf50',
            fg='white',
            command=self.start_timer,
            **button_style
        )
        self.play_btn.pack(side=tk.LEFT, padx=2, pady=4)
        
        # Кнопка Стоп (пауза)
        self.stop_btn = tk.Button(
            main_frame,
            text="⏸",
            bg='#ff9800',
            fg='white',
            command=self.pause_timer,
            **button_style
        )
        self.stop_btn.pack(side=tk.LEFT, padx=2, pady=4)
        
        # Кнопка Копировать
        self.copy_btn = tk.Button(
            main_frame,
            text="📋",
            bg='#2196f3',
            fg='white',
            command=self.copy_time,
            **button_style
        )
        self.copy_btn.pack(side=tk.LEFT, padx=2, pady=4)
        
        # Кнопка Закрыть (крестик)
        self.close_btn = tk.Button(
            main_frame,
            text="✕",
            bg='#dc3545',
            fg='white',
            command=self.close_app,
            font=("Segoe UI", 10, "bold"),
            borderwidth=0,
            cursor='hand2',
            relief='flat',
            padx=8,
            pady=0,
            height=1,
            width=3
        )
        self.close_btn.pack(side=tk.RIGHT, padx=(0, 5), pady=4)
        
        # Статус (компактный)
        self.status_label = tk.Label(
            main_frame,
            text="●",
            font=("Segoe UI", 9),
            bg='#1e1e1e',
            fg='#888888',
            width=2
        )
        self.status_label.pack(side=tk.RIGHT, padx=(0, 5), pady=4)
        
        # Добавляем возможность перетаскивать окно
        self.make_draggable()
        
        # Привязка клавиш
        self.root.bind('<space>', lambda e: self.start_timer() if not self.running else self.pause_timer())
        self.root.bind('<Control-o>', lambda e: self.clear_timer())
        self.root.bind('<Escape>', lambda e: self.close_app())
        
        # При закрытии окна сохраняем время
        self.root.protocol("WM_DELETE_WINDOW", self.close_app)
        
        # Размещаем окно в нижнем правом углу после инициализации
        self.root.after(10, self.position_window_bottom_right)
    
    def position_window_bottom_right(self, margin=50):
        """Размещает окно в нижнем правом углу экрана с отступом"""
        # Получаем размеры экрана
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Получаем размеры окна
        window_width = 390
        window_height = 32
        
        # Вычисляем позицию: правый нижний угол с отступом
        x = screen_width - window_width
        y = screen_height - window_height - margin
        
        # Устанавливаем позицию окна
        self.root.geometry(f"+{x}+{y}")
    
    def create_context_menu(self):
        """Создаёт контекстное меню для окна"""
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Закрыть", command=self.close_app)
        
        # Привязываем контекстное меню к правой кнопке мыши
        self.root.bind("<Button-3>", self.show_context_menu)
    
    def show_context_menu(self, event):
        """Показывает контекстное меню"""
        self.context_menu.post(event.x_root, event.y_root)
    
    def make_draggable(self):
        """Делает окно перетаскиваемым"""
        self.offset_x = 0
        self.offset_y = 0
        
        def start_move(event):
            # Проверяем, что клик не по кнопке
            widget = event.widget
            is_button = False
            while widget:
                if isinstance(widget, tk.Button):
                    is_button = True
                    break
                widget = widget.master
            
            if not is_button:
                self.offset_x = event.x
                self.offset_y = event.y
        
        def do_move(event):
            # Проверяем, что движение не от кнопки
            widget = event.widget
            is_button = False
            while widget:
                if isinstance(widget, tk.Button):
                    is_button = True
                    break
                widget = widget.master
            
            if not is_button:
                x = self.root.winfo_pointerx() - self.offset_x
                y = self.root.winfo_pointery() - self.offset_y
                self.root.geometry(f"+{x}+{y}")
        
        # Привязываем события перетаскивания ко всему окну
        self.root.bind("<Button-1>", start_move)
        self.root.bind("<B1-Motion>", do_move)
    
    def format_time(self, seconds):
        """Форматирует время в ЧЧ:ММ:СС"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    def update_display(self):
        """Обновляет отображение времени"""
        self.time_label.config(text=self.format_time(self.current_time))
    
    def timer_loop(self):
        """Основной цикл таймера (работает в отдельном потоке)"""
        last_update = time.time()
        while self.running:
            now = time.time()
            delta = now - last_update
            last_update = now
            self.current_time += delta
            
            self.root.after(0, self.update_display)
            time.sleep(0.1)
    
    def start_timer(self):
        """Запускает таймер"""
        if not self.running:
            self.running = True
            self.status_label.config(text="▶", fg='#4caf50')
            self.play_btn.config(bg='#45a049')
            self.stop_btn.config(bg='#ff9800')
            
            self.update_thread = threading.Thread(target=self.timer_loop, daemon=True)
            self.update_thread.start()
    
    def pause_timer(self):
        """Останавливает таймер (как пауза)"""
        if self.running:
            self.running = False
            self.status_label.config(text="⏸", fg='#ff9800')
            self.play_btn.config(bg='#4caf50')
            self.stop_btn.config(bg='#ff9800')
    
    def clear_timer(self):
        """Очищает таймер (сбрасывает в 0)"""
        was_running = self.running
        if was_running:
            self.running = False
            # Ждём остановки потока
            time.sleep(0.1)
        
        self.current_time = 0
        self.update_display()
        self.status_label.config(text="✓", fg='#f44336')
        
        if was_running:
            # Если таймер работал, не запускаем автоматически
            self.play_btn.config(bg='#4caf50')
        else:
            self.play_btn.config(bg='#4caf50')
        
        # Возвращаем статус через 2 секунды
        self.root.after(2000, lambda: self.status_label.config(
            text="▶" if self.running else "●",
            fg='#4caf50' if self.running else '#888888'
        ))
    
    def copy_time(self):
        """Копирует текущее время в буфер обмена"""
        time_str = self.format_time(self.current_time)
        self.root.clipboard_clear()
        self.root.clipboard_append(time_str)
        self.status_label.config(text="📋", fg='#2196f3')
        self.root.after(2000, lambda: self.status_label.config(
            text="▶" if self.running else "●",
            fg='#4caf50' if self.running else '#888888'
        ))
    
    def save_time(self):
        """Сохраняет текущее время в файл"""
        try:
            with open(self.save_file, 'w') as f:
                json.dump({'time': self.current_time}, f)
        except:
            pass
    
    def load_time(self):
        """Загружает сохранённое время из файла"""
        try:
            if os.path.exists(self.save_file):
                with open(self.save_file, 'r') as f:
                    data = json.load(f)
                    return data.get('time', 0)
        except:
            pass
        return 0
    
    def close_app(self):
        """Корректное закрытие приложения с сохранением времени"""
        self.save_time()  # Сохраняем время перед закрытием
        self.running = False
        self.root.quit()
        self.root.destroy()
    
    def run(self):
        """Запускает приложение"""
        self.root.mainloop()

if __name__ == "__main__":
    app = SimpleTimer()
    app.run()