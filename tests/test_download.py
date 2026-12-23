import pytest

from download_sh_data import PAGE_URL, find_files

ROW = '<tr><th scope="row">{name}</th><td>1 MiB</td><td><a href="{href}">link</a></td></tr>'


def page(*names: str, panel: str = "dataset-b-panel") -> str:
    rows = "".join(ROW.format(name=name, href=f"ckw/{name}") for name in names)
    return f'<div id="{panel}"><table class="table table-hover"><tbody>{rows}</tbody></table></div>'


def test_lists_newest_month_first_with_full_address():
    old = "ckw_opendata_smartmeter_dataset_b_202412.csv.gz"
    new = "ckw_opendata_smartmeter_dataset_b_202501.csv.gz"
    files = find_files(page(old, new))
    assert list(files) == [new, old]
    assert files[new] == PAGE_URL.replace("index.html", f"ckw/{new}")


def test_ignores_names_that_would_leave_the_target_folder():
    good = "ckw_opendata_smartmeter_dataset_b_202501.csv.gz"
    assert list(find_files(page(f"../../{good}", good))) == [good]


@pytest.mark.parametrize("html", ["", page(), page("x.csv.gz"), page(panel="dataset-a-panel")])
def test_reports_a_changed_page(html):
    with pytest.raises(ValueError, match="Seite umgebaut"):
        find_files(html)
