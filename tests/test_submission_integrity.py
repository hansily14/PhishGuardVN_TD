"""Kiểm tra tĩnh có thể chạy cả khi chưa có checkpoint hoặc tldextract."""
import ast, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def test_python_source_compiles():
    for path in list((ROOT/'phishguard').glob('*.py'))+list((ROOT/'scripts').glob('*.py')):
        ast.parse(path.read_text(encoding='utf-8'),filename=str(path))

def test_experiments_are_preserved():
    required=['reports/week9_url_test_comparison.csv',
              'reports/text_comparison/text_test_comparison.csv',
              'reports/week9_text_robustness_sensitivity.csv',
              'data/reviewed/text_3class_labeled.csv',
              'data/reviewed/se_gold_labeled.csv']
    assert all((ROOT/x).exists() for x in required)

def test_deployment_script_marks_3class_as_not_online():
    src=(ROOT/'scripts'/'check_deployment.py').read_text(encoding='utf-8')
    assert "'three_class_checkpoint_used_by_engine':False" in src
    assert "'engine_runtime_text_task':'binary_source_Legitimate_vs_SpamScam'" in src

def test_models_directory_exists():
    models_dir = ROOT / "models"
    assert models_dir.is_dir(), "Thiếu thư mục models"

    manifest = models_dir / "manifest.json"
    assert manifest.is_file(), "Thiếu models/manifest.json"

    text_model = models_dir / "text_model.joblib"
    assert text_model.is_file(), "Thiếu mô hình SMS nhị phân"
