"""Ukrainian labels (added by AI Garage; not part of the original hire-your-mck).

The renderer writes its fixed labels in English. When meta.language is "uk-UA", this module replaces
them after a slide or sheet is drawn: whole-text matches only, plus a few prefixes that are followed by
the user's own text. Nothing inside the user's sentences is touched.
"""
import re

EXACT = {
    # slides
    "Executive summary": "Головне", "Contents": "Зміст", "Appendix": "Додаток", "SECTION": "РОЗДІЛ",
    "Key questions": "Ключові запитання", "Key takeaways": "Головні висновки", "Next steps": "Наступні кроки",
    "Key takeaways and next steps": "Висновки й наступні кроки",
    "Action": "Дія", "Owner": "Відповідальний", "Timing": "Термін", "Key actions": "Ключові дії",
    "Expected result": "Очікуваний результат", "Description": "Опис", "Impact": "Результат",
    "Assessment": "Оцінка", "Prerequisites": "Передумови", "Benefits": "Переваги", "Concerns": "Ризики",
    "Decision maker": "Хто ухвалює рішення", "Success criteria": "Критерії успіху",
    "Timing and accuracy": "Термін і точність", "Out of scope": "Поза межами", "None agreed": "Не визначено",
    "ILLUSTRATIVE — DATA NEEDED": "ЕСКІЗ · ПОТРІБНІ ДАНІ", "TAKEAWAY TO PROVE": "ЩО ТРЕБА ДОВЕСТИ",
    "DATA NEEDED": "ПОТРІБНІ ДАНІ", "WHAT IS MISSING": "ЧОГО БРАКУЄ", "QUOTE NEEDED": "ПОТРІБНА ЦИТАТА",
    "Source: to be confirmed": "Джерело: уточнюється", "a number to back this up": "цифра на підтвердження",
    "Verdict": "Висновок", "Pass": "Так", "Watch": "Увага", "Fail": "Ні",
    "Weaker": "Слабше", "Stronger": "Сильніше", "Lower": "Менше", "Higher": "Більше", "Weak": "Слабко", "Strong": "Сильно",
    "Shading ranks the rows within each column": "Колір показує місце рядка в межах стовпця",
    "Shading ranks the rows within each column; darker = better": "Колір показує місце рядка в межах стовпця; темніше = краще",
    "New unit or role": "Нова роль", "Changed": "Змінено", "From": "Було", "To": "Стало",
    "Total": "Разом", "Situation": "Ситуація", "Approach": "Підхід", "No data": "Немає даних",
    "Examples, not exhaustive": "Приклади, не повний перелік",
    "How we estimated it": "Як ми це оцінили", "Assumptions": "Припущення", "Change": "Зміна",
    "Driver": "Чинник", "Value": "Значення", "Basis": "Підстава", "Range": "Діапазон",
    "driver at low": "чинник на мінімумі", "driver at high": "чинник на максимумі",
    # workbook
    "Page": "Сторінка", "Title": "Заголовок", "Status": "Статус", "Numbers with a source": "Цифр із джерелом",
    "Numbers still missing": "Цифр бракує", "Sheet": "Аркуш", "Data point": "Показник", "Unit": "Одиниця",
    "Period": "Період", "Source": "Джерело", "Source type": "Тип джерела", "Tier": "Рівень", "Grade": "Надійність",
    "Excerpt": "Цитата з джерела", "Locator": "Де саме", "Accessed": "Дата перегляду", "Used in": "Де використано",
    "How it was calculated": "Як пораховано", "Checks": "Перевірки", "Id": "Код", "Name": "Назва", "Type": "Тип",
    "Publisher": "Видавець", "Published": "Опубліковано", "Primary source (T3)": "Першоджерело (T3)",
    "Why still current": "Чому ще актуальне", "Formula": "Формула", "Low": "Мінімум", "High": "Максимум",
    "Why this range": "Чому такий діапазон", "MISSING": "БРАКУЄ", "needed": "потрібно",
    "web": "вебсторінка", "derived": "розрахунок", "calculated": "розрахунок", "pp": "в. п.", "estimate": "оцінка", "input": "вхідні дані",
    "filled": "готово", "drafted": "чернетка", "ghost": "ескіз",
    "Grade: how far each number has been checked (column Grade on every page sheet)":
        "Надійність: наскільки перевірено кожну цифру (стовпець «Надійність» на аркушах)",
    "How every estimate is built: change an input (blue) and the numbers below it update":
        "Як побудовано кожну оцінку: змініть вхідне число (синє), і залежні цифри перерахуються",
    "Inputs come from the sources listed; estimates are team calculations. Assumptions are listed next to each estimate.":
        "Вхідні числа взято з указаних джерел, оцінки є власними розрахунками. Припущення вказано поруч.",
    "Primary or research source, re-checked on the page, key numbers confirmed by a second source":
        "Першоджерело або дослідження, перевірено на сторінці, ключові цифри підтверджено другим джерелом",
    "Excerpt matches its source; not yet re-checked or not confirmed by a second source":
        "Цитата збігається з джерелом; повторно не перевірено або немає другого джерела",
    "Lower confidence: secondary source, page could not be re-checked, or sources disagree":
        "Нижча надійність: вторинне джерело, сторінку не вдалося перевірити або джерела розходяться",
    "Team estimate: built from sourced inputs with stated assumptions":
        "Власна оцінка: побудовано на даних із джерел і вказаних припущеннях",
}

# text that starts with a fixed label and continues with the user's words
PREFIX = [
    ("Sources: ", "Джерела: "), ("Source: ", "Джерело: "), ("Data needed: ", "Потрібні дані: "), ("Look in: ", "Де шукати: "),
    ("Exhibit: ", "Графік: "), ("Average ", "Середнє "), ("Column width: ", "Ширина стовпця: "), ("CASE  ", "КЕЙС  "),
    ("Case example · ", "Приклад · "), ("Key roles · ", "Ключові ролі · "), ("Accuracy needed: ", "Потрібна точність: "),
    ("Base ", "База "), ("Status: ", "Статус: "), ("From: ", "Від: "), ("MECE: ", "Повнота: "),
]
_LOW = "Lower confidence (secondary source, not re-checked, or sources differ): "

# fixed fragments inside lines the renderer composes itself (source line, workbook checks)
_SRC = [(r"\bteam analysis\b", "власний аналіз")]
_CELL = [(r" · archetype: .*$", ""), (r"\bStatus: |Статус: ", "Статус: "), (r": filled\b", ": готово"),
         (r": drafted\b", ": чернетка"), (r": ghost\b", ": ескіз"),
         (r"not re-checked", "повторно не перевірено"), (r"key number with one source", "ключова цифра з одним джерелом"),
         (r"built on an estimate", "побудовано на оцінці"), (r"derived; weakest input: ", "розрахунок; найслабша вхідна цифра: "),
         (r"\bre-checked\b", "перевірено повторно"), (r" by verify\.py\b", " автоматично"), (r" by verifier\b", " вручну"),
         (r" by user\b", " користувачем"), (r"re-check match", "повторна перевірка: збігається"), (r"re-check not found", "повторна перевірка: не знайдено"),
         (r"re-check unreachable", "повторна перевірка: сторінка недоступна"), (r"second source: ", "друге джерело: "),
         (r"→ live formula: Calculations!", "→ жива формула: Розрахунки!"), (r"\(from ", "(з "),
         (r" value\(s\) shown as “\?” on the slide", " значень показано як «?» на слайді")]
SHEETS = {"Index": "Зміст", "Calculations": "Розрахунки", "Sources": "Джерела"}


def is_uk(meta):
    return str((meta or {}).get("language", "")).lower().startswith("uk")


def tr(text):
    """Translate one run of fixed text; the user's own text comes back unchanged."""
    core = text.strip()
    if not core:
        return text
    if core in EXACT:
        return text.replace(core, EXACT[core])
    if _LOW in text:
        text = text.replace(_LOW, "Нижча надійність (вторинне джерело, не перевірено повторно або джерела розходяться): ")
    for en, uk in PREFIX:
        if text.startswith(en):
            text = uk + text[len(en):]
            if uk.startswith("Джерел"):
                for pat, rep in _SRC:
                    text = re.sub(pat, rep, text)
            break
    text = re.sub(r"^STEP (?=\d+$)", "КРОК ", text)
    text = re.sub(r"^p\. (?=\d)", "с. ", text)
    text = re.sub(r"^(\d{4})-(\d\d)-(\d\d)$", r"\3.\2.\1", text)  # cover date
    text = re.sub(r"(?<=\d) pp\b", " в. п.", text)
    return text


def numbers(text):
    """Ukrainian figures on the slide: 11.6 -> 11,6 and 1,234 -> 1 234. Dates, versions and links stay."""
    if "://" in text or "www." in text:
        return text
    text = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "\u00a0", text)
    return re.sub(r"(?<![\d.])(\d[\d\u00a0]*)\.(\d{1,3})(?!\d)(?!\.\d)", r"\1,\2", text)


def _frames(shapes):
    for sh in shapes:
        if sh.shape_type == 6:  # group
            yield from _frames(sh.shapes)
        elif getattr(sh, "has_table", False) and sh.has_table:
            for row in sh.table.rows:
                for cell in row.cells:
                    yield cell.text_frame
        elif getattr(sh, "has_text_frame", False) and sh.has_text_frame:
            yield sh.text_frame


def slide(sl):
    for tf in _frames(sl.shapes):
        for p in tf.paragraphs:
            for r in p.runs:
                new = numbers(tr(r.text))
                if new != r.text:
                    r.text = new


def workbook(wb):
    renamed = {}
    for ws in wb.worksheets:
        new = SHEETS.get(ws.title) or re.sub(r"\(slide ", "(слайд ", ws.title)[:31]
        renamed[ws.title] = new
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and not c.value.startswith("="):
                    v = c.value
                    if v in renamed:
                        v = renamed[v]
                    elif ws.title == "Index" or c.row <= 4 or v.strip() in EXACT:
                        v = tr(v)
                    for pat, rep in _CELL:
                        v = re.sub(pat, rep, v) if not v.startswith("http") else v
                    c.value = v
                if c.hyperlink is not None and (c.hyperlink.location or c.hyperlink.target or "").lstrip("#").startswith("'"):
                    old = (c.hyperlink.location or c.hyperlink.target).lstrip("#")
                    name = old.split("'")[1]
                    c.hyperlink = "#" + old.replace(name, renamed.get(name, name))
    for ws in wb.worksheets:
        ws.title = renamed[ws.title]
