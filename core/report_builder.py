from html import escape


def build_report(data: dict, reputation: dict) -> str:
    validity = "Да" if data["valid"] else "Нет (только возможный формат)"
    lines = [
        "<b>📡 PhoneScope — результат</b>",
        f"<b>Номер:</b> <code>{escape(data['international'])}</code>",
        f"<b>Страна/регион нумерации:</b> {escape(data['country'])}",
        f"<b>Региональное описание:</b> {escape(data['location'])}",
        f"<b>Тип номера:</b> {escape(data['number_type'])}",
        f"<b>Исходное назначение оператора:</b> {escape(data['original_carrier'])}",
        f"<b>Валидность:</b> {validity}",
        "",
        "<b>Публичная репутация:</b>",
        escape(reputation.get("summary", "Источник репутации не подключён.")),
    ]

    source = reputation.get("source")
    updated_at = reputation.get("updated_at")
    if source:
        lines.append(f"<b>Источник:</b> {escape(str(source)[:80])}")
    if updated_at:
        lines.append(f"<b>Обновлено:</b> {escape(str(updated_at)[:40])}")

    lines.extend([
        "",
        "<i>Жалобы — пользовательские сигналы, а не доказательство мошенничества. "
        "Метаданные плана нумерации не подтверждают владельца или текущего оператора. "
        "Данные могут быть неполными или устаревшими.</i>",
    ])
    return "\n".join(lines)
