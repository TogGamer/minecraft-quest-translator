import os
import re

INPUT_DIR = "quests_uk"
OUTPUT_DIR = "quests_fixed"

os.makedirs(OUTPUT_DIR, exist_ok=True)

def fix_quotes(line):
    """
    Екранує ВСІ внутрішні лапки.
    Приклад:
    "текст "в лапках" тут" -> "текст \"в лапках\" тут"
    """
    if not line.strip().startswith('"') or not line.strip().endswith('"'):
        return line

    inner = line.strip()[1:-1]
    inner = inner.replace('\\', '\\\\')  # фікс бекслешів
    inner = inner.replace('"', '\\"')     # екрануємо ВСІ лапки

    return f"\"{inner}\""

def merge_broken_lines(lines):
    """
    Зливає рядки, які DeepL розірвав навпіл.
    """
    fixed = []
    buffer = ""

    for line in lines:
        stripped = line.strip()

        # Якщо рядок починається з " але не закінчується "
        if stripped.startswith('"') and not stripped.endswith('"'):
            buffer = stripped[1:]  # записуємо без першої лапки
            continue

        # Якщо це продовження попереднього рядка
        if buffer:
            # видаляємо фінальну лапку якщо вона є
            clean = stripped.replace('"', '')
            buffer += " " + clean
            # якщо тут закрився рядок — закінчуємо
            if stripped.endswith('"'):
                fixed.append(f"\"{buffer}\"")
                buffer = ""
            continue

        fixed.append(line)

    # якщо щось залишилося незакритим
    if buffer:
        fixed.append(f"\"{buffer}\"")

    return fixed

def process_file(path_in, path_out):
    with open(path_in, encoding="utf-8") as f:
        data = f.read()

    lines = data.split("\n")

    # Фікс 1: злиття розірваних рядків
    lines = merge_broken_lines(lines)

    # Фікс 3: екранування ВСІХ внутрішніх лапок в рядках
    new_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('"') and stripped.endswith('"'):
            line = fix_quotes(stripped)
        new_lines.append(line)

    with open(path_out, "w", encoding="utf-8") as f:
        f.write("\n".join(new_lines))

    print("✔ Fixed:", path_out)


# ------------------------------
# Запуск обробки всіх SNBT файлів
# ------------------------------
for root, _, files in os.walk(INPUT_DIR):
    for file in files:
        if not file.endswith(".snbt"):
            continue

        in_path = os.path.join(root, file)
        rel = os.path.relpath(in_path, INPUT_DIR)
        out_path = os.path.join(OUTPUT_DIR, rel)
        os.makedirs(os.path.dirname(out_path), exist_ok=True)

        process_file(in_path, out_path)

print("\n🎉 Усі файли виправлено! Збережено у папці:", OUTPUT_DIR)
