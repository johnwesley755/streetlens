from validate_docs import run_validation

def test_documentation_validation_passes():
    checks, failures = run_validation()
    assert checks >= 11
    assert failures == []
