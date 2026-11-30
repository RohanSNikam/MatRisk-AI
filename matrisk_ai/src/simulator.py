from dataclasses import dataclass, field
import random

SCENARIOS = {
    "Rare earth supply crisis": {"commodity_shock": -0.12, "asset_cost_shock": 0.01, "description": "Export restrictions disrupt magnet and battery supply."},
    "Steel quality downgrade": {"commodity_shock": -0.08, "asset_cost_shock": 0.08, "description": "A steel-grade quality issue compresses quality premiums and raises repair costs."},
    "Climate-accelerated corrosion": {"commodity_shock": -0.02, "asset_cost_shock": 0.12, "description": "Heat, humidity and chemical exposure accelerate infrastructure degradation."},
    "Recycled material mandate": {"commodity_shock": 0.025, "asset_cost_shock": 0.04, "description": "A new mandate changes recycled-material premiums and retrofit costs."},
    "Novel alloy substitution": {"commodity_shock": -0.05, "asset_cost_shock": -0.02, "description": "A substitute alloy changes demand and improves some asset maintenance economics."},
}

@dataclass
class MatRiskGame:
    cash: float = 1_000_000.0
    commodity_position: float = 200_000.0
    infrastructure_value: float = 800_000.0
    score: int = 100
    round_no: int = 0
    history: list = field(default_factory=list)

    @property
    def net_worth(self):
        return self.cash + self.commodity_position + self.infrastructure_value

    def apply_action(self, action: str, amount: float = 0.0):
        amount = max(0.0, min(float(amount), self.cash))
        if action == "buy_commodity":
            self.cash -= amount
            self.commodity_position += amount
        elif action == "sell_commodity":
            sold = min(amount, self.commodity_position)
            self.commodity_position -= sold
            self.cash += sold
        elif action == "inspect_asset":
            cost = min(10_000.0, self.cash)
            self.cash -= cost
            self.score = min(120, self.score + 5)
        elif action == "reinforce_asset":
            cost = min(amount, self.cash)
            self.cash -= cost
            self.infrastructure_value += cost * 0.90
            self.score = min(120, self.score + 8)
        elif action != "hold":
            raise ValueError("Unsupported action")
        return self.net_worth

    def inject_scenario(self, name: str):
        if name not in SCENARIOS:
            raise ValueError("Unknown scenario")
        shock = SCENARIOS[name]
        commodity_pnl = self.commodity_position * shock["commodity_shock"]
        asset_loss = self.infrastructure_value * shock["asset_cost_shock"]
        self.commodity_position += commodity_pnl
        self.infrastructure_value -= asset_loss
        self.round_no += 1
        self.score = max(0, self.score + int(commodity_pnl / 10000) - int(asset_loss / 10000))
        record = {"round": self.round_no, "scenario": name, "commodity_pnl": commodity_pnl,
                  "asset_loss": asset_loss, "net_worth": self.net_worth, "score": self.score}
        self.history.append(record)
        return record

    def ai_opponent_action(self):
        # Simple rule-based opponent; replace with a trained policy agent.
        if self.score < 70:
            return "reinforce_asset"
        return random.choice(["hold", "inspect_asset", "sell_commodity"])
