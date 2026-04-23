from services.excel_importer import _normalize_column_name


def test_normalize_column_name():
    assert _normalize_column_name("Start Date") == "start_date"
