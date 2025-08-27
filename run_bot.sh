#!/bin/bash

# Скрипт для запуска CodeFixer Telegram Bot

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Имя процесса
PROCESS_NAME="bot.py"
PID_FILE="bot.pid"
LOG_FILE="bot.log"

# Функция для вывода сообщений
print_message() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Проверка существования Python
check_python() {
    if ! command -v python3 &> /dev/null; then
        if ! command -v python &> /dev/null; then
            print_error "Python не найден. Установите Python 3.9+"
            exit 1
        fi
    fi
}

# Проверка существования .env файла
check_env() {
    if [ ! -f ".env" ]; then
        print_warning "Файл .env не найден. Создаю из примера..."
        if [ -f "config.env.example" ]; then
            cp config.env.example .env
            print_warning "Файл .env создан. Отредактируйте его перед запуском!"
            exit 1
        else
            print_error "Файл config.env.example не найден!"
            exit 1
        fi
    fi
}

# Проверка зависимостей
check_dependencies() {
    print_message "Проверяю зависимости..."
    if [ ! -d "venv" ] && [ ! -d ".venv" ]; then
        print_warning "Виртуальное окружение не найдено. Создаю..."
        python3 -m venv venv
        source venv/bin/activate
        pip install -r requirements.txt
    else
        if [ -d "venv" ]; then
            source venv/bin/activate
        else
            source .venv/bin/activate
        fi
    fi
}

# Создание директории для логов
create_logs_dir() {
    if [ ! -d "logs" ]; then
        mkdir -p logs
        print_message "Создана директория logs/"
    fi
}

# Запуск бота
start_bot() {
    print_message "Запускаю CodeFixer Telegram Bot..."
    
    # Проверки
    check_python
    check_env
    check_dependencies
    create_logs_dir
    
    # Проверка, не запущен ли уже бот
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p $PID > /dev/null 2>&1; then
            print_warning "Бот уже запущен с PID $PID"
            exit 1
        else
            print_warning "PID файл найден, но процесс не запущен. Удаляю..."
            rm -f "$PID_FILE"
        fi
    fi
    
    # Активация виртуального окружения и запуск
    if [ -d "venv" ]; then
        source venv/bin/activate
    else
        source .venv/bin/activate
    fi
    
    # Запуск в фоне
    nohup python "$PROCESS_NAME" > "$LOG_FILE" 2>&1 &
    BOT_PID=$!
    
    # Сохранение PID
    echo $BOT_PID > "$PID_FILE"
    
    print_message "Бот запущен с PID $BOT_PID"
    print_message "Логи сохраняются в $LOG_FILE"
    print_message "Для остановки используйте: ./run_bot.sh stop"
}

# Остановка бота
stop_bot() {
    print_message "Останавливаю CodeFixer Telegram Bot..."
    
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p $PID > /dev/null 2>&1; then
            print_message "Останавливаю процесс $PID..."
            kill $PID
            
            # Ждем завершения
            sleep 2
            
            if ps -p $PID > /dev/null 2>&1; then
                print_warning "Процесс не завершился, принудительно останавливаю..."
                kill -9 $PID
            fi
            
            rm -f "$PID_FILE"
            print_message "Бот остановлен"
        else
            print_warning "Процесс с PID $PID не найден"
            rm -f "$PID_FILE"
        fi
    else
        print_warning "PID файл не найден. Ищу процесс по имени..."
        PIDS=$(pgrep -f "$PROCESS_NAME")
        if [ -n "$PIDS" ]; then
            print_message "Найдены процессы: $PIDS"
            for pid in $PIDS; do
                kill $pid
                print_message "Остановлен процесс $pid"
            done
        else
            print_message "Активные процессы не найдены"
        fi
    fi
}

# Проверка статуса
status_bot() {
    print_message "Проверяю статус CodeFixer Telegram Bot..."
    
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p $PID > /dev/null 2>&1; then
            print_message "✅ Бот запущен с PID $PID"
            print_message "📊 Использование памяти:"
            ps -p $PID -o pid,ppid,cmd,%mem,%cpu --no-headers
        else
            print_warning "❌ PID файл найден, но процесс не запущен"
            rm -f "$PID_FILE"
        fi
    else
        PIDS=$(pgrep -f "$PROCESS_NAME")
        if [ -n "$PIDS" ]; then
            print_message "⚠️ Бот запущен без PID файла. Процессы: $PIDS"
        else
            print_message "❌ Бот не запущен"
        fi
    fi
}

# Показать логи
show_logs() {
    if [ -f "$LOG_FILE" ]; then
        print_message "Последние 50 строк логов:"
        tail -n 50 "$LOG_FILE"
    else
        print_warning "Файл логов не найден"
    fi
}

# Основная логика
case "$1" in
    start)
        start_bot
        ;;
    stop)
        stop_bot
        ;;
    restart)
        stop_bot
        sleep 2
        start_bot
        ;;
    status)
        status_bot
        ;;
    logs)
        show_logs
        ;;
    *)
        echo "Использование: $0 {start|stop|restart|status|logs}"
        echo ""
        echo "Команды:"
        echo "  start   - Запустить бота"
        echo "  stop    - Остановить бота"
        echo "  restart - Перезапустить бота"
        echo "  status  - Показать статус"
        echo "  logs    - Показать логи"
        exit 1
        ;;
esac

exit 0
