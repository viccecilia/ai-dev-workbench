from pathlib import Path
import sys
import sqlite3

WORKBENCH_ROOT = Path(__file__).resolve().parent.parent
PROJECT_ROOT = Path(r"C:\PycharmProjects\pythonProject - 1\planfome")
BUSINESS_DB = PROJECT_ROOT / "dispatch.sqlite3"

if str(WORKBENCH_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKBENCH_ROOT))
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.flow_test_service import run_flow_test


class HybridRow:
    def __init__(self, columns, values):
        self._columns = list(columns)
        self._values = list(values)
        self._map = {self._columns[i]: self._values[i] for i in range(len(self._columns))}

    def __getitem__(self, key):
        if isinstance(key, int):
            return self._values[key]
        return self._map[key]

    def get(self, key, default=None):
        return self._map.get(key, default)

    def keys(self):
        return self._map.keys()

    def items(self):
        return self._map.items()

    def values(self):
        return self._map.values()

    def __iter__(self):
        return iter(self._values)

    def __len__(self):
        return len(self._values)

    def __repr__(self):
        return repr(self._map)


def hybrid_row_factory(cursor, row):
    columns = [col[0] for col in cursor.description]
    return HybridRow(columns, row)


def main():
    flow_code = "FLOW-001"

    conn = sqlite3.connect(BUSINESS_DB)
    conn.row_factory = hybrid_row_factory

    result = run_flow_test(
        conn=conn,
        flow_code=flow_code,
        context={
            "company_abbr": "TESTA",
            "company_name": "TESTA旅行社",
            "company_id": 1,
            "service_date": "2026-04-15",
            "start_time": "10:21",
            "carrier_id": 1,
            "carrier_name": "测试车公司",
            "driver_ref": "DRIVER001",
            "vehicle_ref": "VEH001",
            "operator_user": "workbench",
        },
        project_root=str(WORKBENCH_ROOT),
    )

    print("====== FLOW TEST RESULT ======")
    print(result)
    conn.close()


if __name__ == "__main__":
    main()