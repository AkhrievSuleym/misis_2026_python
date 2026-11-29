# === ВАРИАНТ ===
# ДЗ1 · вариант для: AkhrievSuleym
# Календарь вашей планеты. Годы считаются с нулевого.
#
# Високосность: год високосный, если делится на LEAP_A, кроме тех,
# что делятся на LEAP_B, но делящиеся на LEAP_C — снова високосные.
LEAP_A = 7
LEAP_B = 133
LEAP_C = 665

# Месяцы по порядку: (название, дней в обычный год, дней в високосный год).
# Пользователь вводит номер месяца, первый месяц — номер 1.
MONTHS = [
    ("жолунь", 29, 29),
    ("Токень", 28, 28),
    (" Паберь  ", 28, 28),
    ("Маловодена", 21, 21),
    ("Рилей", 38, 38),
    ("Росагерь", 27, 29),
    ("Некарь", 27, 27),
    ("ЖЕЗОР", 31, 33),
    ("Лусинь", 20, 20),
    ("Веманий", 32, 32),
    ("Гобаст", 34, 34),
    ("Синерь", 25, 25),
]

# Дни недели по порядку. Сколько названий — столько дней в неделе.
WEEKDAYS = [
    "Текад", "Теник", "Панила", "Посорник", "Кетод",
]

# Каким днём недели было 1-е число первого месяца года 0:
# индекс в списке WEEKDAYS (считая с нуля).
FIRST_WEEKDAY = 0

# Проверьте себя:
#   год 4655 — високосный, в нём 344 дня;
#   год 3458 — не високосный, в нём 340 дней;
#   1-е число месяца №8 в 2014 году — Панила.
# === КОНЕЦ ВАРИАНТА ===

# ИИ: с Codex обсуждал условие и алгоритм, сам написал основу кода, проверял программу на больших годах.
# Codex подготовил тестовые примеры и исправления; упрощение обсудили вместе.

# Длины обычного и високосного года.
regular_year_days = 0
leap_year_days = 0
for month in MONTHS:
    regular_year_days += month[1]
    leap_year_days += month[2]

year = int(input("Введите год для проверки (от 0): "))
if year < 0:
    print("Год должен быть неотрицательным: отсчёт начинается с года 0.")
else:
    is_leap_year = year % LEAP_A == 0 and (
        year % LEAP_B != 0 or year % LEAP_C == 0
    )
    if is_leap_year:
        print(f"Год {year} — високосный. Дней в году: {leap_year_days}.")
    else:
        print(f"Год {year} — невисокосный. Дней в году: {regular_year_days}.")

calendar_year = int(input("Введите год для календаря (от 0): "))
month_number = int(input(f"Введите номер месяца (1–{len(MONTHS)}): "))

if calendar_year < 0:
    print("Год должен быть неотрицательным: отсчёт начинается с года 0.")
elif month_number < 1 or month_number > len(MONTHS):
    print(f"Такого месяца нет. Номер должен быть от 1 до {len(MONTHS)}.")
else:
    is_calendar_year_leap = calendar_year % LEAP_A == 0 and (
        calendar_year % LEAP_B != 0 or calendar_year % LEAP_C == 0
    )
    if is_calendar_year_leap:
        days_index = 2
    else:
        days_index = 1

    # Високосные годы до выбранного года.
    candidate_years = (calendar_year + LEAP_A - 1) // LEAP_A
    excluded_years = (calendar_year + LEAP_B - 1) // LEAP_B
    restored_years = (calendar_year + LEAP_C - 1) // LEAP_C
    leap_years_before = candidate_years - excluded_years + restored_years

    # Дни полных лет с поправкой на високосность.
    days_before_month = (
        calendar_year * regular_year_days
        + leap_years_before * (leap_year_days - regular_year_days)
    )

    # Дни предыдущих месяцев.
    for month_index in range(month_number - 1):
        days_before_month += MONTHS[month_index][days_index]

    week_length = len(WEEKDAYS)
    first_weekday = (FIRST_WEEKDAY + days_before_month) % week_length
    selected_month = MONTHS[month_number - 1]
    days_in_month = selected_month[days_index]
    month_name = selected_month[0].strip().capitalize()
    title = f"{month_name} {calendar_year}"

    weekday_labels = []
    cell_width = len(str(days_in_month))
    for weekday in WEEKDAYS:
        label = weekday.strip().capitalize()[:3]
        weekday_labels.append(label)
        cell_width = max(cell_width, len(label))

    # Ширина колонок под заголовок.
    while len(title) > week_length * cell_width + week_length - 1:
        cell_width += 1
    table_width = week_length * cell_width + week_length - 1

    header_cells = []
    for label in weekday_labels:
        header_cells.append(f"{label:>{cell_width}}")
    print(f"\n{title:^{table_width}}")
    print(" ".join(header_cells))

    # Отступ до первого дня месяца.
    week_cells = [" " * cell_width] * first_weekday
    for day in range(1, days_in_month + 1):
        week_cells.append(f"{day:>{cell_width}}")
        if len(week_cells) == week_length:
            print(" ".join(week_cells))
            week_cells = []

    # Последняя неполная неделя.
    if week_cells:
        print(" ".join(week_cells))
