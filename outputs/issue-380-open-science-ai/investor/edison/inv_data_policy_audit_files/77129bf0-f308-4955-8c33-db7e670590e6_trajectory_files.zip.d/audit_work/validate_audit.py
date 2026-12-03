from pathlib import Path
import csv
import pandas as pd

def validate_audit(path="data_policy_audit.csv", input_path="audit_h16_sample.csv"):
    result=pd.read_csv(path, keep_default_na=False)
    original=pd.read_csv(input_path, keep_default_na=False)
    expected=["company","data_class","data_basis","data_source","open_datasets","open_weights","judgment"]
    assert result.columns.tolist()==expected
    assert len(result)==len(original)==36
    assert result.company.tolist()==original.company.tolist()
    assert result.company.is_unique
    assert set(result.data_class).issubset({"closed","partial","open","unclear"})
    assert set(result.open_weights).issubset({"yes","no","unknown"})
    assert set(result.judgment).issubset({0,1})
    assert result.data_source.str.startswith("https://").all()
    for row in result.itertuples():
        assert row.data_basis.startswith('"') and row.data_basis.endswith('"'), row.company
        assert len(row.data_basis.strip('"').split()) <= 40, (row.company,len(row.data_basis.split()))
        if row.data_class in {"partial","open"}:
            assert "https://" in row.open_datasets, row.company
    return result

if __name__=="__main__":
    audit=validate_audit()
    print(audit.data_class.value_counts().reindex(["closed","partial","open","unclear"],fill_value=0).to_string())
