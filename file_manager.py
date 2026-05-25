#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Релизная версия v1.0.0
Файловый менеджер с текстовым интерфейсом
Выполнил: Баранов Степан ТРПО24-1
"""

import os
import shutil
import sys
import hashlib
from pathlib import Path
from datetime import datetime
import config

class FileManager:
    """Основной класс файлового менеджера"""
    
    def __init__(self):
        """Инициализация файлового менеджера"""
        self.base_dir = os.path.abspath(config.BASE_DIRECTORY)
        self.current_dir = self.base_dir
        self.commands = {
            'help': self.show_help,
            'ls': self.list_files,
            'cd': self.change_directory,
            'pwd': self.print_working_directory,
            'mkdir': self.create_directory,
            'rmdir': self.remove_directory,
            'touch': self.create_file,
            'cat': self.read_file,
            'write': self.write_file,
            'rm': self.remove_file,
            'cp': self.copy_file,
            'mv': self.move_file,
            'rename': self.rename_file,
            'info': self.file_info,
            'search': self.search_files,
            'tree': self.show_tree,
            'size': self.directory_size,
            'hash': self.file_hash,
            'quit': self.quit,
            'exit': self.quit
        }
        
    def _is_safe_path(self, path):
        """Проверяет, находится ли путь внутри рабочей директории"""
        try:
            real_path = os.path.realpath(path)
            real_base = os.path.realpath(self.base_dir)
            return real_path.startswith(real_base)
        except Exception:
            return False
    
    def _get_absolute_path(self, path):
        """Возвращает абсолютный путь относительно текущей директории"""
        if os.path.isabs(path):
            abs_path = os.path.normpath(path)
        else:
            abs_path = os.path.normpath(os.path.join(self.current_dir, path))
        
        if not self._is_safe_path(abs_path):
            print(f"Ошибка: Выход за пределы рабочей директории запрещен!")
            print(f"Рабочая директория: {self.base_dir}")
            return None
        
        return abs_path
    
    def show_help(self, args=None):
        """Показывает список доступных команд"""
        print("Доступные команды в файловом менджере")
        print(f"\n{'Команда':<15} {'Описание':<40}")
        print(f"{'help':<15} Показать эту справку")
        print(f"{'ls [path]':<15} Показать содержимое директории")
        print(f"{'cd [path]':<15} Перейти в директорию")
        print(f"{'pwd':<15} Показать текущую директорию")
        print(f"{'mkdir <name>':<15} Создать директорию")
        print(f"{'rmdir <name>':<15} Удалить директорию")
        print(f"{'touch <name>':<15} Создать файл")
        print(f"{'cat <file>':<15} Показать содержимое файла")
        print(f"{'write <file>':<15} Записать текст в файл")
        print(f"{'rm <file>':<15} Удалить файл")
        print(f"{'cp <src> <dst>':<15} Копировать файл/директорию")
        print(f"{'mv <src> <dst>':<15} Переместить/переименовать")
        print(f"{'rename <old> <new>':<15} Переименовать файл")
        print(f"{'info <path>':<15} Показать информацию о файле")
        print(f"{'search <pattern>':<15} Поиск файлов по имени")
        print(f"{'tree [path]':<15} Показать дерево директорий")
        print(f"{'size [path]':<15} Показать размер директории")
        print(f"{'hash <file>':<15} Вычислить MD5 хеш файла")
        print(f"{'quit/exit':<15} Выход из программы")
        
    def list_files(self, args):
        """Выводит содержимое текущей директории"""
        path = args.strip() if args else '.'
        target_dir = self._get_absolute_path(path)
        
        if not target_dir:
            return
        
        if not os.path.exists(target_dir):
            print(f"Путь '{path}' не существует")
            return
        
        if not os.path.isdir(target_dir):
            print(f"'{path}' не является директорией")
            return
        
        print(f"\nСодержимое директории: {target_dir}")
        
        files = []
        dirs = []
        
        try:
            items = os.listdir(target_dir)
            for item in items:
                if not config.SHOW_HIDDEN_FILES and item.startswith('.'):
                    continue
                
                item_path = os.path.join(target_dir, item)
                if os.path.isdir(item_path):
                    dirs.append(item)
                else:
                    files.append(item)
            
            dirs.sort()
            files.sort()
            
            for d in dirs:
                print(f"{d}/")

            for f in files:
                f_path = os.path.join(target_dir, f)
                size = os.path.getsize(f_path)
                size_str = self._format_size(size)
                mod_time = datetime.fromtimestamp(os.path.getmtime(f_path)).strftime("%Y-%m-%d %H:%M")
                print(f"{f:<30} {size_str:>10}  {mod_time}")
            
            print(f"Всего: {len(dirs)} директорий, {len(files)} файлов")
            
        except PermissionError:
            print(f"Нет прав доступа к директории")
        except Exception as e:
            print(f"Ошибка: {e}")
    
    def change_directory(self, args):
        """Изменяет текущую директорию"""
        path = args.strip() if args else '~'
        
        if path == '~':
            target_dir = self.base_dir
        elif path == '..':
            target_dir = os.path.dirname(self.current_dir)
        else:
            target_dir = self._get_absolute_path(path)
        
        if not target_dir:
            return
        
        if not os.path.exists(target_dir):
            print(f"Директория '{path}' не существует")
            return
        
        if not os.path.isdir(target_dir):
            print(f"'{path}' не является директорией")
            return
        
        self.current_dir = target_dir
        print(f"Текущая директория: {self.current_dir}")
    
    def print_working_directory(self, args=None):
        """Выводит текущую рабочую директорию"""
        print(f"Текущая директория: {self.current_dir}")
        print(f"Базовая директория: {self.base_dir}")
    
    def create_directory(self, args):
        """Создает новую директорию"""
        if not args:
            print("Укажите имя директории")
            return
        
        dir_name = args.strip()
        new_dir = self._get_absolute_path(dir_name)
        
        if not new_dir:
            return
        
        try:
            os.makedirs(new_dir, exist_ok=False)
            print(f"Директория '{dir_name}' создана")
        except FileExistsError:
            print(f"Директория '{dir_name}' уже существует")
        except PermissionError:
            print(f"Нет прав для создания директории")
        except Exception as e:
            print(f"Ошибка: {e}")
    
    def remove_directory(self, args):
        """Удаляет директорию"""
        if not args:
            print("Укажите имя директории")
            return
        
        dir_name = args.strip()
        target_dir = self._get_absolute_path(dir_name)
        
        if not target_dir:
            return
        
        if not os.path.exists(target_dir):
            print(f"Директория '{dir_name}' не существует")
            return
        
        if not os.path.isdir(target_dir):
            print(f"'{dir_name}' не является директорией")
            return
        
        if config.CONFIRM_DELETE:
            confirm = input(f"Удалить директорию '{dir_name}' и всё её содержимое? (y/N): ")
            if confirm.lower() != 'y':
                print("Операция отменена")
                return
        
        try:
            shutil.rmtree(target_dir)
            print(f"Директория '{dir_name}' удалена")
        except PermissionError:
            print(f"Нет прав для удаления директории")
        except Exception as e:
            print(f"Ошибка: {e}")
    
    def create_file(self, args):
        """Создает новый пустой файл"""
        if not args:
            print("Укажите имя файла")
            return
        
        file_name = args.strip()
        file_path = self._get_absolute_path(file_name)
        
        if not file_path:
            return
        
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            Path(file_path).touch()
            print(f"Файл '{file_name}' создан")
        except PermissionError:
            print(f"Нет прав для создания файла")
        except Exception as e:
            print(f"Ошибка: {e}")
    
    def read_file(self, args):
        """Выводит содержимое файла"""
        if not args:
            print("Укажите имя файла")
            return
        
        file_name = args.strip()
        file_path = self._get_absolute_path(file_name)
        
        if not file_path:
            return
        
        if not os.path.exists(file_path):
            print(f"Файл '{file_name}' не существует")
            return
        
        if os.path.isdir(file_path):
            print(f"'{file_name}' является директорией")
            return
        
        ext = os.path.splitext(file_path)[1].lower()
        if ext in config.BINARY_EXTENSIONS:
            print(f"Файл '{file_name}' может быть бинарным. Показать? (y/N): ", end='')
            if input().lower() != 'y':
                return
        
        try:
            content = None
            for encoding in config.SUPPORTED_ENCODINGS:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read(config.MAX_READ_SIZE)
                    print(f"\nСодержимое файла '{file_name}' (кодировка: {encoding}):")
                    print(content)
                    if len(content) >= config.MAX_READ_SIZE:
                        print(f"\nПоказаны первые {config.MAX_READ_SIZE} байт")
                    return
                except UnicodeDecodeError:
                    continue
            
            if content is None:
                print(f"\nФайл '{file_name}' (бинарный):")
                with open(file_path, 'rb') as f:
                    data = f.read(256)
                    hex_str = ' '.join(f'{b:02x}' for b in data[:16])
                    print(f"HEX (первые 16 байт): {hex_str}")
                
        except MemoryError:
            print(f"Файл слишком большой")
        except Exception as e:
            print(f"Ошибка: {e}")
    
    def write_file(self, args):
        """Записывает текст в файл"""
        if not args:
            print("Укажите имя файла")
            return
        
        file_name = args.strip()
        file_path = self._get_absolute_path(file_name)
        
        if not file_path:
            return
        
        print(f"Введите текст для записи в файл '{file_name}'")
        print("(Для завершения ввода введите пустую строку или 'EOF'):")
        
        lines = []
        while True:
            line = input()
            if line == '' or line == 'EOF':
                break
            lines.append(line)
        
        content = '\n'.join(lines)
        
        try:
            mode = 'a' if 'append' in args.lower() else 'w'
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Текст записан в файл '{file_name}'")
        except Exception as e:
            print(f"Ошибка: {e}")
    
    def remove_file(self, args):
        """Удаляет файл"""
        if not args:
            print("Укажите имя файла")
            return
        
        file_name = args.strip()
        file_path = self._get_absolute_path(file_name)
        
        if not file_path:
            return
        
        if not os.path.exists(file_path):
            print(f"Файл '{file_name}' не существует")
            return
        
        if os.path.isdir(file_path):
            print(f"'{file_name}' является директорией. Используйте rmdir")
            return
        
        if config.CONFIRM_DELETE:
            confirm = input(f"Удалить файл '{file_name}'? (y/N): ")
            if confirm.lower() != 'y':
                print("Операция отменена")
                return
        
        try:
            os.remove(file_path)
            print(f"Файл '{file_name}' удален")
        except PermissionError:
            print(f"Нет прав для удаления файла")
        except Exception as e:
            print(f"Ошибка: {e}")
    
    def copy_file(self, args):
        """Копирует файл или директорию"""
        parts = args.strip().split()
        if len(parts) != 2:
            print("Использование: cp <источник> <назначение>")
            return
        
        src, dst = parts
        src_path = self._get_absolute_path(src)
        dst_path = self._get_absolute_path(dst)
        
        if not src_path or not dst_path:
            return
        
        if not os.path.exists(src_path):
            print(f"Источник '{src}' не существует")
            return
        
        try:
            if os.path.isdir(src_path):
                shutil.copytree(src_path, dst_path)
            else:
                shutil.copy2(src_path, dst_path)
            print(f"Скопировано '{src}' -> '{dst}'")
        except Exception as e:
            print(f"Ошибка: {e}")
    
    def move_file(self, args):
        """Перемещает файл или директорию"""
        parts = args.strip().split()
        if len(parts) != 2:
            print("Использование: mv <источник> <назначение>")
            return
        
        src, dst = parts
        src_path = self._get_absolute_path(src)
        dst_path = self._get_absolute_path(dst)
        
        if not src_path or not dst_path:
            return
        
        if not os.path.exists(src_path):
            print(f"Источник '{src}' не существует")
            return
        
        try:
            shutil.move(src_path, dst_path)
            print(f"Перемещено '{src}' -> '{dst}'")
        except Exception as e:
            print(f"Ошибка: {e}")
    
    def rename_file(self, args):
        """Переименовывает файл или директорию"""
        parts = args.strip().split()
        if len(parts) != 2:
            print("Использование: rename <старое_имя> <новое_имя>")
            return
        
        old, new = parts
        old_path = self._get_absolute_path(old)
        new_path = self._get_absolute_path(new)
        
        if not old_path or not new_path:
            return
        
        if not os.path.exists(old_path):
            print(f"Файл/директория '{old}' не существует")
            return
        
        try:
            os.rename(old_path, new_path)
            print(f"Переименовано '{old}' -> '{new}'")
        except Exception as e:
            print(f"Ошибка: {e}")
    
    def file_info(self, args):
        """Показывает подробную информацию о файле"""
        if not args:
            print("Укажите путь к файлу")
            return
        
        path = args.strip()
        target = self._get_absolute_path(path)
        
        if not target:
            return
        
        if not os.path.exists(target):
            print(f"'{path}' не существует")
            return
        
        stat = os.stat(target)
        
        print(f"\nИнформация о {'директории' if os.path.isdir(target) else 'файле'}: {target}")
        print(f"  • Полный путь: {os.path.abspath(target)}")
        print(f"  • Тип: {'Директория' if os.path.isdir(target) else 'Файл'}")
        print(f"  • Размер: {self._format_size(stat.st_size)} ({stat.st_size} байт)")
        print(f"  • Создан: {datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  • Изменён: {datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  • Доступ: {oct(stat.st_mode)[-3:]}")
        print(f"  • Владелец: {stat.st_uid}")
    
    def search_files(self, args):
        """Ищет файлы по имени"""
        if not args:
            print("Укажите шаблон поиска")
            return
        
        pattern = args.strip().lower()
        found = []
        
        print(f"\nПоиск файлов по шаблону '{pattern}'...")
        
        for root, dirs, files in os.walk(self.current_dir):
            for file in files:
                if pattern in file.lower():
                    rel_path = os.path.relpath(os.path.join(root, file), self.base_dir)
                    found.append(rel_path)

        if found:
            print(f"Найдено {len(found)} файлов:")
            for f in found[:20]:
                print(f"  • {f}")
            if len(found) > 20:
                print(f"  ... и ещё {len(found)-20} файлов")
        else:
            print("Файлы не найдены")
    
    def show_tree(self, args):
        """Показывает дерево директорий"""
        path = args.strip() if args else '.'
        target_dir = self._get_absolute_path(path)
        
        if not target_dir:
            return
        
        if not os.path.isdir(target_dir):
            print(f"'{path}' не является директорией")
            return
        
        print(f"\nДерево директорий: {target_dir}")
        print("="*60)
        
        def print_tree(dir_path, prefix=""):
            items = sorted(os.listdir(dir_path))
            if not config.SHOW_HIDDEN_FILES:
                items = [i for i in items if not i.startswith('.')]
            
            for i, item in enumerate(items):
                item_path = os.path.join(dir_path, item)
                is_last = (i == len(items) - 1)
                
                if os.path.isdir(item_path):
                    print(f"{prefix}{'└── ' if is_last else '├── '}{item}/")
                    next_prefix = prefix + ("    " if is_last else "│   ")
                    print_tree(item_path, next_prefix)
                else:
                    print(f"{prefix}{'└── ' if is_last else '├── '}{item}")
        
        print_tree(target_dir)
    
    def directory_size(self, args):
        """Вычисляет размер директории"""
        path = args.strip() if args else '.'
        target_dir = self._get_absolute_path(path)
        
        if not target_dir:
            return
        
        if not os.path.exists(target_dir):
            print(f"'{path}' не существует")
            return
        
        total_size = 0
        file_count = 0
        dir_count = 0
        
        for root, dirs, files in os.walk(target_dir):
            dir_count += len(dirs)
            for file in files:
                file_path = os.path.join(root, file)
                try:
                    total_size += os.path.getsize(file_path)
                    file_count += 1
                except OSError:
                    pass
        
        print(f"\nРазмер {'файла' if os.path.isfile(target_dir) else 'директории'} '{path}':")
        print(f"  • Размер: {self._format_size(total_size)}")
        print(f"  • Файлов: {file_count}")
        if os.path.isdir(target_dir):
            print(f"  • Поддиректорий: {dir_count}")
    
    def file_hash(self, args):
        """Вычисляет MD5 хеш файла"""
        if not args:
            print("Укажите имя файла")
            return
        
        file_name = args.strip()
        file_path = self._get_absolute_path(file_name)
        
        if not file_path:
            return
        
        if not os.path.exists(file_path):
            print(f"Файл '{file_name}' не существует")
            return
        
        if os.path.isdir(file_path):
            print(f"'{file_name}' является директорией")
            return
        
        try:
            md5 = hashlib.md5()
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(8192), b''):
                    md5.update(chunk)
            print(f"MD5 хеш файла '{file_name}': {md5.hexdigest()}")
        except Exception as e:
            print(f"Ошибка: {e}")
    
    def _format_size(self, size):
        """Форматирует размер в человекочитаемый вид"""
        for unit in ['Б', 'КБ', 'МБ', 'ГБ', 'ТБ']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} ПБ"
    
    def quit(self, args=None):
        """Выход из программы"""
        print("\nДо свидания!")
        sys.exit(0)
    
    def run(self):
        """Запускает интерактивную сессию"""
        self.print_welcome()
        
        while True:
            try:
                rel_path = os.path.relpath(self.current_dir, self.base_dir)
                if rel_path == '.':
                    prompt = f"\n[{os.path.basename(self.base_dir)}] $ "
                else:
                    prompt = f"\n[{rel_path}] $ "
                
                command_line = input(prompt).strip()
                
                if not command_line:
                    continue
                
                parts = command_line.split(maxsplit=1)
                cmd = parts[0].lower()
                args = parts[1] if len(parts) > 1 else ""

                if cmd in self.commands:
                    self.commands[cmd](args)
                else:
                    print(f"Неизвестная команда: {cmd}")
                    print("Введите 'help' для списка команд")
                    
            except KeyboardInterrupt:
                print("\n\nДля выхода используйте команду 'quit'")
            except Exception as e:
                print(f"Непредвиденная ошибка: {e}")
    
    def print_welcome(self):
        """Выводит приветственное сообщение"""
        print("\n" + "="*70)
        print("Файловый менеджер")
        print("="*70)
        print(f"\nРабочая директория: {self.base_dir}")
        print(f"Текущая директория: {self.current_dir}")
        print("\nСоветы:")
        print(" • Введите 'help' для просмотра всех команд")
        print(" • Используйте 'cd ..' для перехода на уровень выше")
        print(" • Используйте 'quit' для выхода")


def main():
    """Точка входа в программу"""
    if not os.path.exists(config.BASE_DIRECTORY):
        try:
            os.makedirs(config.BASE_DIRECTORY)
            print(f"Создана рабочая директория: {config.BASE_DIRECTORY}")
        except Exception as e:
            print(f"Не удалось создать рабочую директорию: {e}")
            sys.exit(1)
    
    fm = FileManager()
    fm.run()


if __name__ == "__main__":
    main()