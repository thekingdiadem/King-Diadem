"""คำศัพท์ Kernel ต้องมีคำอธิบายภาษาคนครบ และไฟล์หลักต้องชี้มาที่ GLOSSARY"""
from pathlib import Path

KERNEL = Path(__file__).resolve().parent.parent / "KERNEL"
GLOSSARY = (KERNEL / "GLOSSARY.md").read_text(encoding="utf-8")


def test_core_terms_explained():
    for term in ["Choice ≥ 1", "Collapse", "Valid_Option", "MINIMAL_INTERVENTION",
                 "DriftZero", "Waterline", "Decision_Window", "Stop-the-Line",
                 "View Lineage", "LYLA", "VEGA", "AXIS"]:
        assert term in GLOSSARY, term


def test_all_fourteen_kernels_explained():
    for i in range(1, 15):
        assert f"**K{i} " in GLOSSARY, f"K{i}"


def test_main_kernels_link_glossary():
    for name in ["king-diadem-kernel.md", "dharma-governance-kernel.md", "governance-core.md"]:
        assert "GLOSSARY.md" in (KERNEL / name).read_text(encoding="utf-8"), name
