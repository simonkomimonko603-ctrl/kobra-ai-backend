import re
from pathlib import Path


def remap_gcode_text(
    gcode_text: str,
    tool_map: dict[str, str],
    seconds_per_tool_change: int = 55,
) -> dict:
    lines = gcode_text.splitlines(keepends=True)
    tool_pattern = re.compile(r"^\s*(T[0-3])(\b|\s|;|$)", re.IGNORECASE)

    output_lines: list[str] = []
    tool_changes = 0
    last_mapped_tool: str | None = None

    for line in lines:
        match = tool_pattern.match(line)
        if match:
            orig_tool = match.group(1).upper()
            new_tool = tool_map.get(orig_tool, orig_tool).upper()
            if new_tool != last_mapped_tool:
                if last_mapped_tool is not None:
                    tool_changes += 1
                last_mapped_tool = new_tool
            line = re.sub(
                r"(^\s*)T[0-3]",
                rf"\g<1>{new_tool}",
                line,
                count=1,
                flags=re.IGNORECASE,
            )
        output_lines.append(line)

    estimated_extra_seconds = tool_changes * seconds_per_tool_change
    return {
        "tool_changes": tool_changes,
        "estimated_extra_seconds": estimated_extra_seconds,
        "remapped_gcode": "".join(output_lines),
    }


def remap_gcode_tools(
    input_path: str,
    output_path: str,
    tool_map: dict[str, str],
    seconds_per_tool_change: int = 55,
) -> dict:
    source_text = Path(input_path).read_text(encoding="utf-8", errors="replace")
    result = remap_gcode_text(
        gcode_text=source_text,
        tool_map=tool_map,
        seconds_per_tool_change=seconds_per_tool_change,
    )
    Path(output_path).write_text(result["remapped_gcode"], encoding="utf-8")
    return {
        "input_path": input_path,
        "output_path": output_path,
        "tool_changes": result["tool_changes"],
        "estimated_extra_seconds": result["estimated_extra_seconds"],
    }