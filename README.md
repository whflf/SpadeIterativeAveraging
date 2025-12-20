# Iterative Averaging With Neighbors

Проект на базе фреймворка SPADE для реализации алгоритма итеративного усреднения между агентами.

## Структура проекта

* `src/main.py` — основной файл для запуска системы.
* `src/averaging_agent.py` — описание класса агента и его поведения.
* `src/config.py` — настройки подключения (XMPP-сервер, аккаунты) и топология графа агентов.
* `requirements.txt` — зависимости проекта.

## Пример работы программы
![Скриншот работы программы 1](assets/program1.png)
![Скриншот работы программы 2](assets/program2.png)

Программа работает до тех пор, пока все агенты не достигнут точности 1e-6 по отношению к истинному среднему.

## Граф из примера
![Граф из примера](assets/graph.png)

Граф задаётся списком списков соседей для каждой вершины в файле ``config.py``, нумерация с 0. 

---

## Инструкция по развертыванию

``git clone https://github.com/whflf/SpadeIterativeAveraging.git``

### 1. Создание виртуального окружения
Находясь в корневой директории проекта (`SpadeIterativeAveraging`), выполните команду:

**Windows:**
```bash
python -m venv .venv
```

**Linux/macOS:**
```bash
python3 -m venv .venv
```

### 2. Активация окружения

**Windows:**
```bash
.venv\Scripts\activate
```

**Linux/macOS:**
```bash
source .venv/bin/activate
```

### 3. Установка зависимостей
Установите необходимые библиотеки:
```bash
pip install --upgrade pip
pip install -r src/requirements.txt
```

---

## Запуск приложения
Для запуска проекта используйте команду из корня:
```bash
python src/main.py
```

---

