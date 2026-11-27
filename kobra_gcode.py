import re
from pathlib import Path


def remap_gcode_tools(
    input_path: str,
    output_path: str,
    tool_map: dict[str, str],
    seconds_per_tool_change: int = 55,
) -> dict:
    """
    Prepíše príkazy výmeny nástroja (napr. {"T0": "T2"}) v G-code súbore
    a vráti štatistiku o počte zmien farieb a odhadovanom čase.
    """
    src = Path(input_path)
    dst = Path(output_path)

    tool_pattern = re.compile(r"\b(T[0-7])\b")
    tool_changes = 0
    last_tool = None
    out_lines = []

    with src.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            stripped = line.strip()
            # Ignoruj komentáre pri prepisovaní príkazov
            code_part, comment_part = (
                line.split(";", 1) if ";" in line else (line, "")
            )

            def repl(match):
                nonlocal tool_changes, last_tool
                found = match.group(1)
                if found != last_tool:
                    tool_changes += 1
                    last_tool = found
                return tool_map.get(found, found)

            if not stripped.startswith(";"):
                code_part = tool_pattern.sub(repl, code_part)

            new_line = f"{code_part};{comment_part}" if comment_part else code_part
            out_lines.append(new_line)

    dst.write_text("".join(out_lines), encoding="utf-8")

    ace_extra_minutes = round((tool_changes * seconds_per_tool_change) / 60, 1)
    return {
        "saved_file": str(dst),
        "tool_changes_count": tool_changes,
        "estimated_ace_overhead_minutes": ace_extra_minutes,
    }


if __name__ == "__main__":
    # Príklad: všetko, čo bolo na T0, pôjde na T2 (3. slot v ACE 2 Pro)
    stats = remap_gcode_tools(
        input_path="model.gcode",
        output_path="model_upraveny.gcode",
        tool_map={"T0": "T2"},
        seconds_per_tool_change=55,
    )
    print("Hotovo:", stats)