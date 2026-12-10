# === ВАРИАНТ ===
# ДЗ3 · вариант для: AkhrievSuleym
# Логи — в папке hw3/logs/ (их создал hw_variant.py). Файл <сервер>.log пишет сервер <сервер>.
# SERVER_TIMEZONES: сервер -> часовой пояс, где он стоит (имя для zoneinfo.ZoneInfo).
# Время в строке без пояса (без Z и без +03:00) — местное время сервера в этом поясе.
SERVER_TIMEZONES = {
    "gateway": "Asia/Novosibirsk",
    "notify": "Europe/Moscow",
    "orders": "Europe/Warsaw",
    "queue": "Europe/Helsinki",
    "storage": "Europe/Paris",
}
# === КОНЕЦ ВАРИАНТА ===

# ИИ: с Codex разобрал условие, кодировки и повторный час.
# Codex помог с реализацией, подготовил тесты и проверил отчёты.

from datetime import datetime, timezone
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo


LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
MOSCOW = ZoneInfo("Europe/Moscow")


def read_log(path: Path) -> str:
    """Читает лог в UTF-8, UTF-8 с BOM или CP1251."""
    content = path.read_bytes()
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError:
        return content.decode("cp1251")


def parse_log_line(line: str) -> tuple[datetime, str, str]:
    """Возвращает время, уровень и сообщение из одной записи."""
    parts = line.strip().split(" | ", maxsplit=2)
    if len(parts) != 3:
        raise ValueError("ожидались время, уровень и сообщение через ' | '")

    time_text, level, message = parts
    if level not in LEVELS:
        raise ValueError(f"неизвестный уровень {level!r}")

    # Так UTC со знаком Z разбирается и на Python 3.9.
    if time_text.endswith("Z"):
        time_text = time_text[:-1] + "+00:00"
    return datetime.fromisoformat(time_text), level, message


def collect_logs(logs_dir: Path) -> tuple[list[tuple[datetime, str, str]], list[dict]]:
    """Собирает корректные записи в UTC и список битых строк."""
    records = []
    bad_lines = []
    for path in sorted(logs_dir.glob("*.log")):
        previous_local = None
        fold = 0
        for line_no, line in enumerate(read_log(path).splitlines(), start=1):
            if not line.strip():
                continue
            try:
                moment, level, message = parse_log_line(line)
            except ValueError as error:
                reason = str(error)
                bad_lines.append({"file": path.name, "line_no": line_no, "reason": reason})
                print(f"{path.name}:{line_no}: {reason}")
                continue

            # Пояс сервера нужен только для времени без смещения.
            if moment.tzinfo is None:
                zone = ZoneInfo(SERVER_TIMEZONES[path.stem])
                first_pass = moment.replace(tzinfo=zone, fold=0)
                second_pass = first_pass.replace(fold=1)

                # У повторного часа два смещения. Сравниваем местные часы.
                if first_pass.utcoffset() == second_pass.utcoffset():
                    fold = 0
                elif previous_local is not None and moment < previous_local:
                    fold = 1
                previous_local = moment
                moment = first_pass if fold == 0 else second_pass

            records.append((moment.astimezone(timezone.utc), level, message))
    return records, bad_lines


def find_longest_gap(moments: list[datetime]) -> dict:
    """Находит самый длинный промежуток между соседними событиями."""
    ordered = sorted(moments)
    if len(ordered) < 2:
        return {"start": "", "end": "", "seconds": 0}

    start, end = ordered[:2]
    longest = end - start
    for left, right in zip(ordered[1:], ordered[2:]):
        gap = right - left
        if gap > longest:
            start, end = left, right
            longest = gap

    return {
        "start": start.astimezone(MOSCOW).isoformat(),
        "end": end.astimezone(MOSCOW).isoformat(),
        "seconds": int(longest.total_seconds()),
    }


def build_report(records: list[tuple[datetime, str, str]], bad_lines: list[dict]) -> dict:
    """Считает статистику по корректным записям."""
    levels = {level: 0 for level in LEVELS}
    hours = {f"{hour:02d}": 0 for hour in range(24)}
    error_counts = {}
    for moment, level, message in records:
        levels[level] += 1
        if level != "ERROR":
            continue

        hour = moment.astimezone(MOSCOW).strftime("%H")
        hours[hour] += 1
        pattern = re.sub(r"\d+", "<N>", message)
        error_counts[pattern] = error_counts.get(pattern, 0) + 1

    top = sorted(error_counts.items(), key=lambda item: (-item[1], item[0]))[:5]
    return {
        "levels": levels,
        "errors_by_hour_msk": hours,
        "top_errors": [[pattern, count] for pattern, count in top],
        "longest_gap": find_longest_gap([moment for moment, _, _ in records]),
        "bad_lines": bad_lines,
    }


def format_text_report(report: dict) -> str:
    """Собирает отчёт, начиная с предполагаемого простоя."""
    gap = report["longest_gap"]
    lines = ["Чёрный ящик. Отчёт по логам"]
    if gap["start"]:
        minutes, seconds = divmod(gap["seconds"], 60)
        lines.extend([
            "",
            "Предполагаемый простой (самый длинный промежуток без записей)",
            f"Начало (МСК): {gap['start']}",
            f"Конец (МСК): {gap['end']}",
            f"Длительность: {minutes} мин {seconds:02d} с ({gap['seconds']} с)",
        ])
    else:
        lines.append("Для оценки простоя нужно хотя бы две корректные записи.")

    lines.extend(["", "Записи по уровням"])
    for level, count in report["levels"].items():
        lines.append(f"{level}: {count}")

    lines.extend(["", "Ошибки ERROR по часам (МСК)"])
    for hour, count in report["errors_by_hour_msk"].items():
        lines.append(f"{hour}:00 — {count}")

    lines.extend(["", "Самые частые шаблоны ERROR"])
    for pattern, count in report["top_errors"]:
        lines.append(f"{count} — {pattern}")
    if not report["top_errors"]:
        lines.append("Ошибок ERROR нет.")

    bad_lines = report["bad_lines"]
    lines.extend(["", f"Битые строки ({len(bad_lines)})"])
    for entry in bad_lines:
        lines.append(f"{entry['file']}:{entry['line_no']}: {entry['reason']}")
    return "\n".join(lines) + "\n"


def main() -> None:
    folder = Path(__file__).resolve().parent
    records, bad_lines = collect_logs(folder / "logs")
    report = build_report(records, bad_lines)
    json_text = json.dumps(report, ensure_ascii=False, indent=2)
    (folder / "report.json").write_text(json_text + "\n", encoding="utf-8")
    (folder / "report.txt").write_text(format_text_report(report), encoding="utf-8")
    print(f"Готовы report.json и report.txt. Записей: {len(records)}, битых: {len(bad_lines)}.")


if __name__ == "__main__":
    main()
