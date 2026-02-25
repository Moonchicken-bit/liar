from pathlib import Path

try:
    from docx import Document
except ImportError as exc:
    raise SystemExit("python-docx 未安装，请先执行 pip install python-docx") from exc


def add_line(doc: "Document", line: str) -> None:
    stripped = line.strip()
    if not stripped:
        doc.add_paragraph("")
        return

    if stripped.startswith("### "):
        doc.add_heading(stripped[4:], level=3)
    elif stripped.startswith("## "):
        doc.add_heading(stripped[3:], level=2)
    elif stripped.startswith("# "):
        doc.add_heading(stripped[2:], level=1)
    elif stripped.startswith("|") and stripped.endswith("|"):
        # 保留表格原始文本，避免临时解析错误
        doc.add_paragraph(stripped)
    else:
        doc.add_paragraph(stripped)


def main() -> None:
    md_path = Path("系统功能性能配置说明.md")
    if not md_path.exists():
        raise SystemExit(f"未找到 {md_path}")

    doc = Document()
    for line in md_path.read_text(encoding="utf-8").splitlines():
        add_line(doc, line)

    output = md_path.with_suffix(".docx")
    doc.save(output)
    print(f"Word 文档已生成：{output}")


if __name__ == "__main__":
    main()



