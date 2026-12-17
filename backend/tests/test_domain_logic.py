from app.routers.domain import _budget_totals

class Line:
    def __init__(self, currency, quantity, unit_cost):
        self.currency, self.quantity, self.unit_cost = currency, quantity, unit_cost

def test_budget_totals_group_by_currency():
    result = _budget_totals([Line("DJF", 2, 100), Line("DJF", 1, 50), Line("USD", 3, 10)])
    assert result == {"DJF": 250, "USD": 30}
