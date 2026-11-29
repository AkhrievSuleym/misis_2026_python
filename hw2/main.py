# === ВАРИАНТ ===
# ДЗ2 · вариант для: AkhrievSuleym
# Журнал трат из общего чата — как есть. Каждая трата делится поровну
# между её участниками. Компания («все») — все люди из ALIASES.
LOG = """
Наташа — 1 204.00 ₽, мороженое, все кроме Сергея
Саша заплатил 5200₽ за трансфер, на всех
Таня — 2 465, кафе, все кроме саши, сергея и Юлии
Юля: сувениры 2 017.00, на Наталью, Сашу, Татьяну, юлию
yulya заплатила 3 450 ₽ за пиццу, на всех
татьяна заплатила 12530р за аренду машины, на всех
Татьяна: завтрак 847 руб, на наталью, Сергея, Юлю, Александра
юлия — 1 183 р, кино, все кроме Сережи, Александра
yulya: сувениры 2017 р, на Александра, Наталью, Юлию и Татьяну
"""

# Как человека могут написать в журнале (ключ — в нижнем регистре)
# → кто это на самом деле.
ALIASES = {
    "александр": "Александр", "саша": "Александр", "александра": "Александр",
    "сашу": "Александр", "саши": "Александр", "sasha": "Александр",
    "наталья": "Наталья", "наташа": "Наталья", "наталью": "Наталья",
    "наташу": "Наталья", "натальи": "Наталья", "наташи": "Наталья",
    "natasha": "Наталья",
    "сергей": "Сергей", "серёжа": "Сергей", "сережа": "Сергей",
    "сергея": "Сергей", "серёжу": "Сергей", "сережу": "Сергей",
    "серёжи": "Сергей", "сережи": "Сергей", "seryozha": "Сергей",
    "татьяна": "Татьяна", "таня": "Татьяна", "татьяну": "Татьяна",
    "таню": "Татьяна", "татьяны": "Татьяна", "тани": "Татьяна",
    "tanya": "Татьяна",
    "юлия": "Юлия", "юля": "Юлия", "юлию": "Юлия", "юлю": "Юлия",
    "юлии": "Юлия", "юли": "Юлия", "yulya": "Юлия",
}
# === КОНЕЦ ВАРИАНТА ===

# ИИ: с Codex обсуждал условие и разбор строк, выбрал правило для дублей.
# Codex помогал с правками и подготовил тестовые примеры.

# Собираем участников и задаём нулевые балансы.
people = set(ALIASES.values())
balances = {}
for person in sorted(people):
    balances[person] = 0

payers = set()  # Кто уже платил.
in_every_expense = people.copy()  # Кто участвовал во всех учтённых тратах.
seen_expenses = set()  # Ключи уже учтённых трат.
total_spent = 0  # Общая сумма трат в копейках.

# Проходим журнал построчно, пропуская пустые записи.
for raw_line in LOG.split("\n"):
    line = " ".join(raw_line.lower().split())
    if not line:
        continue

    # Выбираем разбор по формату записи.
    if " — " in line:
        # После тире идут сумма, покупка и участники.
        payer_name, details = line.split(" — ", 1)
        amount_text, item, selection = details.split(", ", 2)
    elif ":" in line:
        # После двоеточия сумма стоит за названием покупки.
        payer_name, details = line.split(":", 1)
        purchase, selection = details.split(", ", 1)
        purchase = purchase.rstrip(" ₽руб")

        # Ищем начало суммы справа налево.
        amount_start = len(purchase)
        while amount_start > 0 and purchase[amount_start - 1] in "0123456789. ":
            amount_start -= 1
        item = purchase[:amount_start].strip()
        amount_text = purchase[amount_start:]
    else:
        # В записи «заплатил … за …» покупку отделяет «за».
        payer_name, _, details = line.split(" ", 2)
        amount_text, purchase = details.split(" за ", 1)
        item, selection = purchase.split(", ", 1)

    # Берём полное имя плательщика и переводим сумму в копейки.
    payer = ALIASES[payer_name.strip()]
    amount_parts = amount_text.rstrip(" ₽руб").replace(" ", "").split(".", 1)
    amount = int(amount_parts[0]) * 100
    if len(amount_parts) == 2:
        amount += int(amount_parts[1].ljust(2, "0"))

    # Определяем, на кого делится трата.
    if selection == "на всех":
        participants = people
    else:
        excludes = selection.startswith("все кроме ")
        prefix = "все кроме " if excludes else "на "
        names = selection[len(prefix):].replace(" и ", ", ")
        selected_people = set()
        # Приводим имена из списка к полным.
        for name in names.split(","):
            selected_people.add(ALIASES[name.strip()])
        participants = people - selected_people if excludes else selected_people

    # Сравниваем записи по четырём полям. Порядок имён не важен.
    ordered_participants = sorted(participants)
    expense = (payer, amount, item.strip(), tuple(ordered_participants))
    if expense in seen_expenses:
        continue
    seen_expenses.add(expense)

    # Зачисляем платёж и обновляем список общих участников.
    total_spent += amount
    balances[payer] += amount
    payers.add(payer)
    in_every_expense &= participants

    # Вычитаем доли. Остаток раздаём по копейке по алфавиту.
    share = amount // len(ordered_participants)
    extra = amount % len(ordered_participants)
    for index, person in enumerate(ordered_participants):
        balances[person] -= share
        if index < extra:
            balances[person] -= 1

# Разделяем должников и тех, кому должны.
debtors = []
creditors = []
for person in sorted(people):
    if balances[person] < 0:
        debtors.append(person)
    elif balances[person] > 0:
        creditors.append(person)

# Считаем переводы на копии балансов.
remaining = balances.copy()
transfers = []
debtor_index = 0
creditor_index = 0
# Сопоставляем текущего должника и получателя.
while debtor_index < len(debtors) and creditor_index < len(creditors):
    debtor = debtors[debtor_index]
    creditor = creditors[creditor_index]
    amount = min(-remaining[debtor], remaining[creditor])
    transfers.append((debtor, creditor, amount))
    remaining[debtor] += amount
    remaining[creditor] -= amount
    # Переходим дальше по каждому списку, где остаток стал нулём.
    if remaining[debtor] == 0:
        debtor_index += 1
    if remaining[creditor] == 0:
        creditor_index += 1

print(f"Учтено трат: {len(seen_expenses)}")
print(f"Всего потрачено: {total_spent // 100}.{total_spent % 100:02d} ₽")

# Печатаем исходные балансы со знаком.
print("\nБалансы:")
for person in sorted(people):
    balance = balances[person]
    if balance < 0:
        sign = "-"
    elif balance > 0:
        sign = "+"
    else:
        sign = ""
    amount = abs(balance)
    print(f"{person}: {sign}{amount // 100}.{amount % 100:02d} ₽")

never_paid = ", ".join(sorted(people - payers))
participated_everywhere = ", ".join(sorted(in_every_expense)) if seen_expenses else ""
print(f"Ни разу не платили: {never_paid or 'никто'}")
print(f"Участвовали во всех тратах: {participated_everywhere or 'никто'}")

# Выводим переводы в алфавитном порядке.
print("\nПереводы:")
if transfers:
    for debtor, creditor, amount in sorted(transfers):
        print(f"{debtor} → {creditor}: {amount // 100}.{amount % 100:02d} ₽")
else:
    print("Переводы не нужны.")
